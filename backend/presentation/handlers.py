"""Mengubah hasil dan error menjadi respons HTTP."""
import logging

from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from business_logic.exceptions import DomainError


def film_out(f):
    keys = ("id", "title", "genre", "duration", "price", "status", "cast", "director", "rating",
            "age", "synopsis", "poster")
    return {**{k: getattr(f, k) for k in keys}, "cinemas": [c.name for c in f.cinemas],
            "times": [t.time for t in f.times],
            "studios": [{"cinema": s.cinema.name, "name": s.name, "rows": s.rows, "cols": s.cols} for s in f.studios]}


def booking_out(b):
    s = b.schedule
    return {"token": b.token, "film_id": s.film_id, "film": s.film.title, "cinema": s.cinema.name, "studio": s.studio.name,
            "date": s.date.isoformat(), "time": s.time, "seats": [x.seat for x in b.seats],
            "total": b.total, "method": b.payment.method, "name": b.user.name, "email": b.user.email}


def error_response(status, code, message, **extra):
    return JSONResponse({"detail": message, "error": code, **extra}, status_code=status)


def register_handlers(app):
    @app.exception_handler(DomainError)
    async def domain(_, e: DomainError):  # kesalahan bisnis
        return error_response(e.status_code, e.code, e.message)

    @app.exception_handler(RequestValidationError)
    async def validation(_, e):  # kesalahan validasi (tanpa mengembalikan isi input)
        errors = [{"field": ".".join(str(p) for p in x["loc"][1:]), "message": x["msg"]} for x in e.errors()]
        text = "; ".join(f"{x['field']}: {x['message']}" for x in errors)
        return error_response(422, "VALIDATION_ERROR", text, errors=errors)

    @app.exception_handler(Exception)
    async def system(_, e):  # kesalahan sistem, detail hanya di log server
        logging.getLogger("app").exception("Unhandled error", exc_info=e)
        return error_response(500, "SYSTEM_ERROR", "Terjadi kesalahan pada server.")
