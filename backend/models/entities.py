import datetime as dt

from sqlalchemy import Column, ForeignKey, String, Table, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from data_access.database import Base


def now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)


film_cinemas = Table(
    "film_cinemas", Base.metadata,
    Column("film_id", ForeignKey("films.id", ondelete="CASCADE"), primary_key=True),
    Column("cinema_id", ForeignKey("cinemas.id"), primary_key=True),
)


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(255), unique=True)
    password_hash: Mapped[str] = mapped_column(String(100))
    role: Mapped[str] = mapped_column(String(10), default="user")


class Cinema(Base):
    __tablename__ = "cinemas"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)


film_studios = Table(
    "film_studios", Base.metadata,
    Column("film_id", ForeignKey("films.id", ondelete="CASCADE"), primary_key=True),
    Column("studio_id", ForeignKey("studios.id"), primary_key=True),
)


class Studio(Base):
    __tablename__ = "studios"
    __table_args__ = (UniqueConstraint("cinema_id", "name"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    cinema_id: Mapped[int] = mapped_column(ForeignKey("cinemas.id"))
    name: Mapped[str] = mapped_column(String(50))
    rows: Mapped[int]
    cols: Mapped[int]
    cinema: Mapped[Cinema] = relationship()

    def seats(self) -> set[str]:
        return {f"{chr(65 + r)}{c + 1}" for r in range(self.rows) for c in range(self.cols)}


class Film(Base):
    __tablename__ = "films"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(150), unique=True)
    genre: Mapped[str] = mapped_column(String(50))
    duration: Mapped[int]
    price: Mapped[int]
    status: Mapped[str] = mapped_column(String(10))
    cast: Mapped[str] = mapped_column("cast_names", Text)
    director: Mapped[str] = mapped_column(String(150))
    rating: Mapped[float]
    age: Mapped[str] = mapped_column(String(10))
    synopsis: Mapped[str] = mapped_column(Text)
    poster: Mapped[str] = mapped_column(String(500), default="")
    cinemas: Mapped[list[Cinema]] = relationship(secondary=film_cinemas)
    studios: Mapped[list[Studio]] = relationship(secondary=film_studios)
    times: Mapped[list["FilmTime"]] = relationship(cascade="all, delete-orphan", order_by="FilmTime.time")


class FilmTime(Base):
    __tablename__ = "film_times"
    film_id: Mapped[int] = mapped_column(ForeignKey("films.id", ondelete="CASCADE"), primary_key=True)
    time: Mapped[str] = mapped_column(String(5), primary_key=True)


class Schedule(Base):
    __tablename__ = "schedules"
    __table_args__ = (UniqueConstraint("film_id", "studio_id", "date", "time"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    film_id: Mapped[int] = mapped_column(ForeignKey("films.id"))
    cinema_id: Mapped[int] = mapped_column(ForeignKey("cinemas.id"))
    studio_id: Mapped[int] = mapped_column(ForeignKey("studios.id"))
    studio: Mapped[Studio] = relationship()
    date: Mapped[dt.date]
    time: Mapped[str] = mapped_column(String(5))
    film: Mapped[Film] = relationship()
    cinema: Mapped[Cinema] = relationship()


class Booking(Base):
    __tablename__ = "bookings"
    id: Mapped[int] = mapped_column(primary_key=True)
    token: Mapped[str] = mapped_column(String(36), unique=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    schedule_id: Mapped[int] = mapped_column(ForeignKey("schedules.id"))
    total: Mapped[int]
    created_at: Mapped[dt.datetime] = mapped_column(default=now)
    user: Mapped[User] = relationship()
    schedule: Mapped[Schedule] = relationship()
    seats: Mapped[list["BookingSeat"]] = relationship(cascade="all, delete-orphan")
    payment: Mapped["Payment"] = relationship(cascade="all, delete-orphan", uselist=False)


class BookingSeat(Base):
    __tablename__ = "booking_seats"
    # Penjamin utama: satu kursi tidak bisa terjual dua kali pada jadwal yang sama
    __table_args__ = (UniqueConstraint("schedule_id", "seat", name="uq_schedule_seat"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("bookings.id", ondelete="CASCADE"))
    schedule_id: Mapped[int] = mapped_column(ForeignKey("schedules.id"))
    seat: Mapped[str] = mapped_column(String(3))


class Payment(Base):
    __tablename__ = "payments"
    id: Mapped[int] = mapped_column(primary_key=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("bookings.id", ondelete="CASCADE"), unique=True)
    method: Mapped[str] = mapped_column(String(20))
    reference: Mapped[str] = mapped_column(String(50))
    amount: Mapped[int]


class Review(Base):
    __tablename__ = "reviews"
    __table_args__ = (UniqueConstraint("user_id", "film_id"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    film_id: Mapped[int] = mapped_column(ForeignKey("films.id", ondelete="CASCADE"))
    content: Mapped[str] = mapped_column(Text)
    grade: Mapped[str] = mapped_column(String(1))
    similarity_score: Mapped[float]
    notes: Mapped[str] = mapped_column(Text)
    is_fallback: Mapped[bool]


class AuditLog(Base):
    __tablename__ = "audit_logs"
    id: Mapped[int] = mapped_column(primary_key=True)
    ip_address: Mapped[str] = mapped_column(String(45))
    endpoint: Mapped[str] = mapped_column(String(300))
    status_code: Mapped[int]
    created_at: Mapped[dt.datetime] = mapped_column(default=now)
