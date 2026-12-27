from typing import Literal

from fastapi import APIRouter, Depends, Request, Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

import config
from business_logic.posters import UPLOADS, PosterStorage
from audit_log.tracker import MemoryLogTracker
from business_logic.exceptions import AuthError, ForbiddenError
from business_logic.payments import default_payments
from business_logic.reports import AdminOverviewGenerator, CsvExporter, SalesReportGenerator, SalesTrendGenerator
from business_logic.service import AuthService, AuditService, BookingService, FilmService, ReviewService
from data_access.repository import Repository
from presentation.handlers import booking_out, film_out
from schemas.dto import BookingIn, FilmIn, LoginIn, RegisterIn, ReviewIn

router = APIRouter(prefix="/api")
bearer = HTTPBearer(auto_error=False)


def get_repo(request: Request):
    with request.app.state.sessions() as session:
        yield Repository(session)


def auth_service(repo=Depends(get_repo)):
    return AuthService(repo, config.SECRET_TOKEN)


def film_service(repo=Depends(get_repo)):
    return FilmService(repo)


def booking_service(repo=Depends(get_repo)):
    return BookingService(repo, default_payments(), config.TIMEZONE)


def review_service(request: Request, repo=Depends(get_repo)):
    return ReviewService(repo, request.app.state.evaluator)


def current_user(cred: HTTPAuthorizationCredentials = Depends(bearer), auth=Depends(auth_service)):
    if not cred:
        raise AuthError("Silakan masuk terlebih dahulu.")
    return auth.user_from_token(cred.credentials)


def admin(user=Depends(current_user)):
    if user.role != "admin":
        raise ForbiddenError("Khusus admin.")
    return user


@router.post("/auth/register", status_code=201)
def register(body: RegisterIn, auth=Depends(auth_service)):
    user = auth.register(body.name, body.email, body.password)
    return {"email": user.email, "name": user.name}


@router.post("/auth/login")
def login(body: LoginIn, auth=Depends(auth_service)):
    token, user = auth.login(body.email, body.password)
    return {"access_token": token, "user": {"email": user.email, "name": user.name, "role": user.role}}


@router.get("/films")
def list_films(films=Depends(film_service)):
    return [film_out(f) for f in films.all()]


@router.get("/films/{film_id}")
def get_film(film_id: int, films=Depends(film_service)):
    return film_out(films.get(film_id))


@router.post("/films", status_code=201, dependencies=[Depends(admin)])
def create_film(body: FilmIn, films=Depends(film_service)):
    return film_out(films.save(body.model_dump()))


@router.put("/films/{film_id}", dependencies=[Depends(admin)])
def update_film(film_id: int, body: FilmIn, films=Depends(film_service)):
    return film_out(films.save(body.model_dump(), film_id))


@router.delete("/films/{film_id}", status_code=204, dependencies=[Depends(admin)])
def delete_film(film_id: int, films=Depends(film_service)):
    films.delete(film_id)
    return Response(status_code=204)


@router.get("/seats")
def seats(film_id: int, cinema: str, date: str, time: str, studio: str = "Studio 1", service=Depends(booking_service)):
    return service.taken(film_id, cinema, studio, date, time)


def customer(user=Depends(current_user)):
    if user.role == "admin":
        raise ForbiddenError("Admin tidak bisa memesan tiket.")
    return user


@router.post("/bookings", status_code=201)
def create_booking(body: BookingIn, user=Depends(customer), service=Depends(booking_service)):
    return booking_out(service.book(user, **body.model_dump()))


@router.get("/bookings")
def my_bookings(user=Depends(customer), service=Depends(booking_service)):
    return [booking_out(b) for b in service.mine(user)]


@router.get("/bookings/{token}")
def get_booking(token: str, user=Depends(current_user), service=Depends(booking_service)):
    return booking_out(service.get(user, token))


def review_out(r):
    return {k: getattr(r, k) for k in ("id", "film_id", "content", "grade", "similarity_score", "notes", "is_fallback")}


@router.post("/films/{film_id}/reviews", status_code=201)
def create_review(film_id: int, body: ReviewIn, user=Depends(current_user), service=Depends(review_service)):
    return review_out(service.create(user, film_id, body.content))


@router.get("/films/{film_id}/reviews")
def list_reviews(film_id: int, service=Depends(review_service)):
    return [review_out(r) for r in service.all(film_id)]


@router.get("/stats", dependencies=[Depends(admin)])
@router.get("/reports/summary", dependencies=[Depends(admin)])
def report(repo=Depends(get_repo)):
    return SalesReportGenerator(repo).generate()


@router.get("/reports/export", dependencies=[Depends(admin)])
def export_report(repo=Depends(get_repo)):
    rows = SalesReportGenerator(repo).generate()["per_film"]
    return Response(CsvExporter().export(rows), media_type="text/csv",
                    headers={"Content-Disposition": "attachment; filename=laporan.csv"})


def audit_service(repo=Depends(get_repo)):
    return AuditService(repo, MemoryLogTracker())


@router.get("/audit-logs", dependencies=[Depends(admin)])
def audit_logs(service=Depends(audit_service)):
    return [{"time": x.created_at.isoformat() + "Z", "ip_address": x.ip_address, "endpoint": x.endpoint,
             "status_code": x.status_code} for x in service.recent()]


@router.get("/audit-logs/stats", dependencies=[Depends(admin)])
def audit_stats(service=Depends(audit_service)):
    return service.stats()


@router.post("/posters", status_code=201, dependencies=[Depends(admin)])
async def upload_poster(request: Request):
    data = await request.body()
    return {"path": PosterStorage(UPLOADS).save(data)}


Period = Literal["today", "week", "month", "year", "all"]


@router.get("/reports/sales", dependencies=[Depends(admin)])
def sales(period: Period = "today", repo=Depends(get_repo)):
    return SalesTrendGenerator(repo, period, config.TIMEZONE).generate()


@router.get("/admin/overview", dependencies=[Depends(admin)])
def overview(repo=Depends(get_repo)):
    return AdminOverviewGenerator(repo).generate()
