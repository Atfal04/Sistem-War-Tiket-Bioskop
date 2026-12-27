"""Aturan bisnis. Bergantung pada abstraksi yang disuntikkan lewat constructor (DIP)."""
import datetime as dt
import threading
import uuid
from zoneinfo import ZoneInfo

import bcrypt
import jwt

from audit_log.tracker import LogEntry

from business_logic.exceptions import (AuthError, ConflictError, InvalidBookingError,
                                       NotFoundError, SeatTakenError)
from data_access.interfaces import (IBookingRepository, IFilmRepository, ILogRepository,
                                    IReviewRepository, IUserRepository)
from data_access.repository import DuplicateError
from models.entities import Booking, BookingSeat, Film, Payment, Review, Schedule, User



_BOOKING_LOCK = threading.Lock()


class AuthService:
    def __init__(self, repository: IUserRepository, secret: str):
        self.repo, self.secret = repository, secret

    def register(self, name, email, password, role="user"):
        if len(password.encode()) > 72:
            raise InvalidBookingError("Kata sandi terlalu panjang.")
        hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        try:
            return self.repo.save(User(name=name, email=email.lower(), password_hash=hashed, role=role))
        except DuplicateError:
            raise ConflictError("Email sudah terdaftar. Silakan masuk.") from None

    def login(self, email, password):
        user = self.repo.user_by_email(email.lower())
        if not user or len(password.encode()) > 72 or not bcrypt.checkpw(password.encode(), user.password_hash.encode()):
            raise AuthError("Email atau kata sandi salah.")
        expires = dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=2)
        token = jwt.encode({"sub": str(user.id), "exp": expires}, self.secret, algorithm="HS256")
        return token, user

    def user_from_token(self, token):
        try:
            user_id = int(jwt.decode(token, self.secret, algorithms=["HS256"])["sub"])
        except (jwt.PyJWTError, KeyError, ValueError):
            raise AuthError("Sesi tidak valid. Silakan masuk lagi.") from None
        user = self.repo.user(user_id)
        if not user:
            raise AuthError("Akun tidak ditemukan.")
        return user


class FilmService:
    def __init__(self, repository: IFilmRepository):
        self.repo = repository

    def all(self):
        return self.repo.films()

    def get(self, film_id):
        film = self.repo.film(film_id)
        if not film:
            raise NotFoundError("Film tidak ditemukan.")
        return film

    def save(self, data: dict, film_id=None):
        film = self.get(film_id) if film_id else Film()
        cinemas, times = data.pop("cinemas"), data.pop("times")
        studios = data.pop("studios", ["Studio 1"])
        for key, value in data.items():
            setattr(film, key, value)
        self.repo.set_film_relations(film, cinemas, times, studios)
        if not film.studios:
            raise InvalidBookingError("Studio tidak ditemukan.")
        try:
            return self.repo.save(film)
        except DuplicateError:
            raise ConflictError("Judul film sudah ada.") from None

    def delete(self, film_id):
        film = self.get(film_id)
        if self.repo.film_has_schedule(film_id):
            raise ConflictError("Film sudah punya transaksi sehingga tidak bisa dihapus.")
        self.repo.delete(film)


class BookingService:
    def __init__(self, repository: IBookingRepository, payments: dict, timezone="Asia/Makassar", clock=None):
        self.repo, self.payments = repository, payments
        zone = ZoneInfo(timezone)
        self.clock = clock or (lambda: dt.datetime.now(zone).replace(tzinfo=None))

    def _validate(self, film_id, cinema_name, studio_name, date, time, seats):
        film = self.repo.film(film_id)
        if not film:
            raise NotFoundError("Film tidak ditemukan.")
        if film.status != "now":
            raise InvalidBookingError("Film ini belum bisa dipesan.")
        studio = self._studio(film, cinema_name, studio_name)
        if not studio or time not in [t.time for t in film.times]:
            raise InvalidBookingError("Jadwal tidak tersedia untuk film ini.")
        try:
            show = dt.datetime.fromisoformat(f"{date}T{time}")
        except ValueError:
            raise InvalidBookingError("Tanggal tidak valid.") from None
        now = self.clock()
        if show < now:
            raise InvalidBookingError("Jam tayang sudah lewat.")
        if show.date() > now.date() + dt.timedelta(days=6):
            raise InvalidBookingError("Pemesanan hanya sampai 6 hari ke depan.")
        if len(set(seats)) != len(seats) or not set(seats) <= studio.seats():
            raise InvalidBookingError("Pilihan kursi tidak valid.")
        return film, studio, show.date()

    @staticmethod
    def _studio(film, cinema, name):
        return next((s for s in film.studios if s.cinema.name == cinema and s.name == name), None)

    def _schedule(self, film, studio, date, time):
        found = self.repo.schedule(film.id, studio.id, date, time)
        if found:
            return found
        try:
            return self.repo.save(Schedule(film_id=film.id, cinema_id=studio.cinema_id, studio_id=studio.id, date=date, time=time))
        except DuplicateError:  # dibuat request lain pada saat bersamaan
            return self.repo.schedule(film.id, studio.id, date, time)

    def taken(self, film_id, cinema_name, studio_name, date, time):
        film = self.repo.film(film_id)
        studio = film and self._studio(film, cinema_name, studio_name)
        try:
            day = dt.date.fromisoformat(date)
        except ValueError:
            raise InvalidBookingError("Tanggal tidak valid.") from None
        return sorted(set(self.repo.taken_seats_at(studio.id, day, time))) if studio else []

    def book(self, *args, **kwargs):
        # Satu pemesanan diproses sampai tersimpan sebelum yang berikutnya diperiksa
        with _BOOKING_LOCK:
            return self._book(*args, **kwargs)

    def _book(self, user, film_id, cinema, date, time, seats, method, studio="Studio 1"):
        film, room, day = self._validate(film_id, cinema, studio, date, time, seats)
        payment = self.payments.get(method)
        if not payment:
            raise InvalidBookingError("Metode pembayaran tidak dikenal.")
        schedule = self._schedule(film, room, day, time)
        if set(seats) & set(self.repo.taken_seats_at(room.id, day, time)):
            raise SeatTakenError("Kursi sudah dipesan.")
        total = film.price * len(seats)
        booking = Booking(
            token=str(uuid.uuid4()), user_id=user.id, schedule_id=schedule.id, total=total,
            seats=[BookingSeat(schedule_id=schedule.id, seat=s) for s in seats],
            payment=Payment(method=method, amount=total, reference=payment.pay(total)),
        )
        try:
            return self.repo.save(booking)  # satu transaksi: booking, kursi, pembayaran
        except DuplicateError:
            raise SeatTakenError("Kursi sudah dipesan.") from None

    def mine(self, user):
        return self.repo.bookings_of(user.id)

    def get(self, user, token):
        booking = self.repo.booking_by_token(token)
        # Tiket milik orang lain dianggap tidak ada
        if not booking or (booking.user_id != user.id and user.role != "admin"):
            raise NotFoundError("Tiket tidak ditemukan.")
        return booking


class ReviewService:
    def __init__(self, repository: IReviewRepository, evaluator):
        self.repo, self.evaluator = repository, evaluator

    def create(self, user, film_id, content):
        film = self.repo.film(film_id)
        if not film:
            raise NotFoundError("Film tidak ditemukan.")
        result = self.evaluator.evaluate(content, film.synopsis)
        try:
            return self.repo.save(Review(user_id=user.id, film_id=film_id, content=content, **result.model_dump()))
        except DuplicateError:
            raise ConflictError("Kamu sudah mengulas film ini.") from None

    def all(self, film_id):
        return self.repo.reviews_of(film_id)


class AuditService:
    def __init__(self, repository: ILogRepository, tracker):
        self.repo, self.tracker = repository, tracker

    def recent(self):
        return self.repo.logs()

    def stats(self):
        for x in self.repo.all_logs():
            self.tracker.record_log(LogEntry(x.ip_address, x.endpoint, x.status_code))
        return self.tracker.summary()
