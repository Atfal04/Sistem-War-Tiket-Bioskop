import os

os.environ["SECRET_TOKEN"] = "rahasia-khusus-testing-minimal-32-karakter"

import pytest
from fastapi.testclient import TestClient

from ai_evaluator.evaluator import LocalRuleEvaluator
from business_logic.service import AuthService
from data_access.database import Base, make_session_factory
from data_access.repository import Repository
from main import create_app
import config

FILM = {"title": "Film Uji", "genre": "Drama", "duration": 100, "price": 40000, "status": "now",
        "cinemas": ["Cinema A"], "times": ["23:59"], "cast": "X", "director": "Y", "rating": 8,
        "age": "13+", "synopsis": "Sahabat menyelamatkan sekolah di pesisir.", "poster": ""}


@pytest.fixture
def client(tmp_path):
    sessions = make_session_factory(f"sqlite:///{tmp_path}/test.db")
    Base.metadata.create_all(sessions.kw["bind"])
    with sessions() as s:
        AuthService(Repository(s), config.SECRET_TOKEN).register("Admin", "admin@uji.com", "admin12345", "admin")
    return TestClient(create_app(sessions, LocalRuleEvaluator()))


def login(client, email, password="password123"):
    r = client.post("/api/auth/login", json={"email": email, "password": password})
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture
def admin(client):
    return login(client, "admin@uji.com", "admin12345")


@pytest.fixture
def user(client):
    client.post("/api/auth/register", json={"name": "Budi", "email": "budi@uji.com", "password": "password123"})
    return login(client, "budi@uji.com")


@pytest.fixture
def film_id(client, admin):
    return client.post("/api/films", json=FILM, headers=admin).json()["id"]
