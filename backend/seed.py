"""Mengisi admin dan film contoh. Aman dijalankan berulang."""
import config
from business_logic.service import AuthService, FilmService
from data_access.database import make_session_factory
from data_access.repository import Repository

A, B, C = "Cinema Panakkukang", "Cinema Pettarani", "Cinema Tamalanrea"
FIELDS = ("title", "genre", "duration", "price", "status", "cinemas", "times", "cast", "director",
          "rating", "age", "synopsis", "poster")
FILMS = [
    ("Laskar Senja", "Drama", 118, 40000, "now", [A, B], ["13:00", "16:00", "19:00"], "Raka Pratama, Nadia Putri", "Andi Saputra", 8.2, "13+", "Sekelompok sahabat di pesisir berjuang menyelamatkan sekolah mereka.", "/posters/laskar-senja.jpg"),
    ("Orbit Terakhir", "Fiksi ilmiah", 132, 45000, "now", [C, A], ["14:15", "17:45", "21:15"], "Dimas Arya, Sinta Maharani", "Lia Kurniawan", 7.9, "13+", "Seorang astronaut harus memilih antara pulang atau menyelesaikan misinya.", "/posters/orbit-terakhir.jpg"),
    ("Rumah di Ujung Kabut", "Horor", 105, 40000, "soon", [B], ["20:00"], "Ayu Lestari, Bima Saka", "Reza Fahlevi", 0, "17+", "Sebuah keluarga menempati rumah tua yang menyimpan rahasia.", "/posters/rumah-di-ujung-kabut.jpg"),
    ("Jejak Hujan", "Romantis", 110, 40000, "now", [A, B], ["12:30", "15:30", "20:30"], "Pemeran contoh", "Sutradara contoh", 7.5, "13+", "Sinopsis contoh.", "/posters/jejak-hujan.jpg"),
    ("Kode Merah", "Aksi", 110, 40000, "now", [A, B], ["12:30", "15:30", "20:30"], "Pemeran contoh", "Sutradara contoh", 8.0, "13+", "Sinopsis contoh.", "/posters/kode-merah.jpg"),
    ("Pulau Cahaya", "Petualangan", 110, 40000, "soon", [A, B], ["12:30", "15:30", "20:30"], "Pemeran contoh", "Sutradara contoh", 0, "13+", "Sinopsis contoh.", "/posters/pulau-cahaya.jpg"),
]


def seed():
    with make_session_factory(config.DATABASE_URL)() as session:
        repo = Repository(session)
        if len(config.ADMIN_PASSWORD) < 8:
            raise SystemExit("Isi ADMIN_PASSWORD (minimal 8 karakter) di .env")
        if not repo.user_by_email(config.ADMIN_EMAIL):
            AuthService(repo, config.SECRET_TOKEN).register("Admin", config.ADMIN_EMAIL, config.ADMIN_PASSWORD, "admin")
        if not repo.films():
            for row in FILMS:
                FilmService(repo).save(dict(zip(FIELDS, row)))
    print("Seed selesai.")


if __name__ == "__main__":
    seed()
