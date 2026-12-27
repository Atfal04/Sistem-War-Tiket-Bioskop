"""Satu-satunya lapisan yang berbicara dengan database (ORM, aman dari SQL injection)."""
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from data_access.interfaces import (IBookingRepository, IFilmRepository, ILogRepository,
                                    IReviewRepository, IUserRepository)
from models.entities import (Studio, AuditLog, Booking, BookingSeat, Cinema, Film, FilmTime,
                             Review, Schedule, User)


class DuplicateError(Exception):
    """Melanggar constraint unik atau foreign key."""


class Repository(IUserRepository, IFilmRepository, IBookingRepository, IReviewRepository, ILogRepository):
    def __init__(self, session):
        self.session = session

    def save(self, entity):
        self.session.add(entity)
        self.commit()
        return entity

    def commit(self):
        try:
            self.session.commit()
        except IntegrityError as error:
            self.session.rollback()
            raise DuplicateError() from error

    def delete(self, entity):
        self.session.delete(entity)
        self.commit()

    def user_by_email(self, email):
        return self.session.scalar(select(User).where(User.email == email))

    def user(self, user_id):
        return self.session.get(User, user_id)

    def films(self):
        return self.session.scalars(select(Film).order_by(Film.id)).all()

    def film(self, film_id):
        return self.session.get(Film, film_id)

    def count_films(self):
        return self.session.scalar(select(func.count(Film.id)))

    def cinema(self, name):
        return self.session.scalar(select(Cinema).where(Cinema.name == name))

    def set_film_relations(self, film, cinema_names, times, studio_names):
        with self.session.no_autoflush:
            film.cinemas = [self.cinema(n) or Cinema(name=n) for n in cinema_names]
            for c in film.cinemas:
                if c.id is None or not self.session.scalar(select(Studio.id).where(Studio.cinema_id == c.id).limit(1)):
                    self.session.add_all([Studio(cinema=c, name=f"Studio {i}", rows=r, cols=k)
                                          for i, (r, k) in enumerate([(5, 8), (6, 10), (8, 12)], 1)])
            self.session.flush()
            film.studios = [s for c in film.cinemas for s in self.session.scalars(
                select(Studio).where(Studio.cinema_id == c.id, Studio.name.in_(studio_names)))]
            current = {t.time: t for t in film.times}
            film.times = [current.get(t) or FilmTime(time=t) for t in times]

    def schedule(self, film_id, studio_id, date, time):
        return self.session.scalar(select(Schedule).filter_by(
            film_id=film_id, studio_id=studio_id, date=date, time=time))

    def film_has_schedule(self, film_id):
        return self.session.scalar(select(Schedule.id).where(Schedule.film_id == film_id).limit(1)) is not None

    def taken_seats(self, schedule_id):
        return self.session.scalars(select(BookingSeat.seat).where(BookingSeat.schedule_id == schedule_id)).all()

    def taken_seats_at(self, studio_id, date, time):
        """Kursi terjual di ruangan dan jam yang sama, apa pun filmnya atau baris jadwalnya."""
        query = (select(BookingSeat.seat).join(Schedule, Schedule.id == BookingSeat.schedule_id)
                 .where(Schedule.studio_id == studio_id, Schedule.date == date, Schedule.time == time))
        return self.session.scalars(query).all()

    def bookings_of(self, user_id):
        return self.session.scalars(
            select(Booking).where(Booking.user_id == user_id).order_by(Booking.id.desc())).all()

    def booking_by_token(self, token):
        return self.session.scalar(select(Booking).where(Booking.token == token))

    def all_bookings(self):
        return self.session.scalars(select(Booking)).all()

    def reviews_of(self, film_id):
        return self.session.scalars(select(Review).where(Review.film_id == film_id)).all()

    def add_log(self, entry):
        self.save(AuditLog(**entry._asdict()))

    def logs(self, limit=200):
        return self.session.scalars(select(AuditLog).order_by(AuditLog.id.desc()).limit(limit)).all()

    def all_logs(self):
        return self.session.scalars(select(AuditLog)).all()
