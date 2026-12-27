"""Memastikan SECRET_TOKEN terbaca tanpa menampilkan isinya."""
from config import SECRET_TOKEN

if len(SECRET_TOKEN) < 32:
    raise SystemExit("SECRET_TOKEN belum diisi atau kurang dari 32 karakter.")
print(f"SECRET_TOKEN terbaca: {'*' * 8} ({len(SECRET_TOKEN)} karakter)")
