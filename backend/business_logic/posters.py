"""Menyimpan gambar poster (SRP). Jenis file dicek dari isinya, nama dibuat server."""
import uuid
from pathlib import Path

from business_logic.exceptions import InvalidBookingError

UPLOADS = Path(__file__).resolve().parents[1] / "uploads"


class PosterStorage:
    def __init__(self, folder):
        self.folder = Path(folder)

    def save(self, data: bytes) -> str:
        ext = ("jpg" if data.startswith(b"\xff\xd8\xff") else "png" if data.startswith(b"\x89PNG")
               else "webp" if data[8:12] == b"WEBP" else None)
        if not ext or len(data) > 3_000_000:
            raise InvalidBookingError("Gunakan gambar JPG, PNG, atau WEBP maksimal 3 MB.")
        self.folder.mkdir(exist_ok=True)
        name = f"{uuid.uuid4().hex}.{ext}"
        (self.folder / name).write_bytes(data)
        return f"/uploads/{name}"
