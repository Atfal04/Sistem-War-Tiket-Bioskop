import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

import config
from business_logic.posters import UPLOADS
from ai_evaluator.evaluator import FakeVendorClient, LocalRuleEvaluator, MockAIEvaluator
from audit_log.tracker import LogEntry, MemoryLogTracker
from data_access.database import make_session_factory
from data_access.repository import Repository
from presentation.handlers import error_response, register_handlers
from presentation.routes import router
from retry_fallback.resilient import ResilientEvaluator


def create_app(sessions=None, evaluator=None) -> FastAPI:
    if len(config.SECRET_TOKEN) < 32:
        raise RuntimeError("Isi SECRET_TOKEN (minimal 32 karakter) di backend/.env")
    app = FastAPI(title="Sistem War Ticket Bioskop")
    app.state.sessions = sessions or make_session_factory(config.DATABASE_URL)
    app.state.evaluator = evaluator or ResilientEvaluator(
        MockAIEvaluator(FakeVendorClient(config.AI_API_KEY, config.AI_FAIL_MODE)), LocalRuleEvaluator())
    app.state.tracker = MemoryLogTracker()

    @app.middleware("http")
    async def audit(request: Request, call_next):
        try:
            response = await call_next(request)
        except Exception:
            logging.getLogger("app").exception("Unhandled error")
            response = error_response(500, "SYSTEM_ERROR", "Terjadi kesalahan pada server.")
        if request.method != "OPTIONS" and request.url.path.startswith("/api"):
            # Hanya metode dan path: tanpa body, query, password, atau token
            entry = LogEntry(request.client.host if request.client else "unknown",
                             f"{request.method} {request.url.path}"[:300], response.status_code)
            app.state.tracker.record_log(entry)
            try:
                with app.state.sessions() as session:
                    Repository(session).add_log(entry)
            except Exception:
                logging.getLogger("app").exception("Audit log gagal disimpan")
        return response

    app.add_middleware(CORSMiddleware, allow_origins=config.CORS_ORIGINS,
                       allow_methods=["*"], allow_headers=["Authorization", "Content-Type"])
    register_handlers(app)
    app.include_router(router)
    UPLOADS.mkdir(exist_ok=True)
    app.mount("/uploads", StaticFiles(directory=UPLOADS), name="uploads")
    return app
