from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class Strict(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)


class RegisterIn(Strict):
    name: str = Field(min_length=3, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)


class LoginIn(Strict):
    email: EmailStr
    password: str = Field(min_length=1, max_length=72)


class FilmIn(Strict):
    title: str = Field(min_length=3, max_length=150)
    genre: str = Field(min_length=1, max_length=50)
    duration: int = Field(ge=1, le=600)
    price: int = Field(ge=1000, le=1_000_000)
    status: Literal["now", "soon"]
    cinemas: list[str] = Field(min_length=1)
    times: list[str] = Field(min_length=1)
    studios: list[str] = Field(default=["Studio 1"], min_length=1)
    cast: str = Field(min_length=1)
    director: str = Field(min_length=1, max_length=150)
    rating: float = Field(ge=0, le=10)
    age: str = Field(min_length=1, max_length=10)
    synopsis: str = Field(min_length=1)
    poster: str = Field(default="", max_length=500)

    @field_validator("times")
    @classmethod
    def valid_times(cls, value):
        import re
        if not all(re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", t) for t in value):
            raise ValueError("Jam harus berformat HH:MM")
        return sorted(set(value))

    @field_validator("cinemas")
    @classmethod
    def valid_cinemas(cls, value):
        names = list(dict.fromkeys(v.strip() for v in value if v.strip()))
        if not names or any(len(n) > 100 for n in names):
            raise ValueError("Nama bioskop tidak valid")
        return names


class BookingIn(Strict):
    film_id: int = Field(ge=1)
    cinema: str = Field(min_length=1)
    studio: str = "Studio 1"
    date: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$")
    time: str = Field(pattern=r"^\d{2}:\d{2}$")
    seats: list[str] = Field(min_length=1)
    method: Literal["QRIS", "m-Banking", "E-wallet"]


class ReviewIn(Strict):
    content: str = Field(min_length=10, max_length=1000)
