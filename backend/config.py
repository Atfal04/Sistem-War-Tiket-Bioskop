"""Konfigurasi dibaca dari environment (.env), tidak ditulis di dalam kode."""
import os

from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "")
SECRET_TOKEN = os.getenv("SECRET_TOKEN", "")
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@bioskop.test")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "")
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
TIMEZONE = os.getenv("TIMEZONE", "Asia/Makassar")
AI_API_KEY = os.getenv("AI_API_KEY", "")
AI_FAIL_MODE = os.getenv("AI_FAIL_MODE", "none")
