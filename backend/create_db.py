"""Membuat database MySQL jika belum ada."""
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

from config import DATABASE_URL

url = make_url(DATABASE_URL)
with create_engine(url.set(database="")).connect() as db:
    db.execute(text(f"CREATE DATABASE IF NOT EXISTS `{url.database}` CHARACTER SET utf8mb4"))
    print("Database siap.")
