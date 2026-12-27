"""Mengisi film sedang dan akan tayang (data per 27 Des 2026). Jalankan dari folder backend: python isi_film.py"""
import re

import config
from business_logic.service import FilmService
from data_access.database import make_session_factory
from data_access.repository import Repository

CINEMAS = ["Cinema Panakkukang", "Cinema Pettarani", "Cinema Tamalanrea"]
TIMES = [["12:00", "15:30", "19:00"], ["13:00", "17:00", "21:00"], ["11:30", "16:00", "20:00"]]
CONTOH = {"Laskar Senja", "Orbit Terakhir", "Rumah di Ujung Kabut", "Jejak Hujan", "Kode Merah", "Pulau Cahaya"}
NA = "Belum tersedia"

# judul, status, genre, durasi, harga, usia, rating, sutradara, pemeran, sinopsis
FILMS = [
    ("Avengers: Doomsday", "now", "Aksi, Fiksi ilmiah", 150, 50000, "13+", 7.1, "Anthony Russo, Joe Russo",
     "Robert Downey Jr., Chris Hemsworth, Chris Evans, Anthony Mackie, Pedro Pascal",
     "Para pahlawan dari tiga dunia bersatu menghadapi ancaman Doctor Doom."),
    ("Dune: Part Three", "now", "Fiksi ilmiah, Petualangan", 150, 50000, "13+", 7.7, "Denis Villeneuve",
     "Timothee Chalamet, Zendaya, Florence Pugh, Robert Pattinson, Anya Taylor-Joy",
     "Sebagai kaisar, Paul Atreides menghadapi pengkhianatan dan akibat dari kekuasaannya."),
    ("King", "now", "Aksi, Thriller", 197, 45000, "17+", 0, "Siddharth Anand",
     "Shah Rukh Khan, Suhana Khan, Deepika Padukone, Anil Kapoor",
     "Seorang pembunuh berbahaya dan muridnya terjebak dalam perjalanan penuh balas dendam."),
    ("Datang Akan Pergi", "now", "Horor, Drama", 98, 40000, "13+", 0, "Upi Avianto",
     "Iqby Gazza, Jeremie Moeremans, Baim Alkatiri, Widuri Puteri",
     "Perayaan kelulusan di hutan berubah mencekam saat Bara dan temannya bertemu sebuah sekte."),
    ("Filosofi Teras", "now", "Drama keluarga", 112, 40000, "13+", 0, "Affandi Abdul Rachman",
     "Sherina Munaf, Zee Asadel, Rangga Nattra, Lydia Kandou",
     "Nea harus melunasi utang besar peninggalan ayahnya sambil belajar menghadapi tekanan hidup."),
    ("5cm: Revolusi Hati", "now", "Drama, Petualangan", 121, 40000, "13+", 0, "Emil Heradi",
     "Roman King, Wironggo Vercaemer, Ali Fikry, Bima Sena",
     "Persahabatan dan janji empat remaja diuji oleh cinta pertama dan perjalanan jauh."),
    ("Desember Jani", "now", "Drama keluarga", 101, 35000, "SU", 0, "Ariani Darmawan",
     "Tutie Kirana, Chempa Puteri, Sigi Wimala",
     "Jani menyimpan rahasia tentang kakaknya yang pergi dari rumah tanpa pamit."),
    ("3726 MDPL", "now", "Drama romantis", 94, 35000, "13+", 0, "Fahmi J. Saad",
     "Abun Sungkar, Callista Arum, Rey Bong",
     "Rangga mengajak Andini mendaki Rinjani untuk menyatakan cinta, lalu masa lalu Andini datang."),
    ("Once Upon a Time in the Middle East", "now", "Drama, Perang", 140, 40000, "13+", 0, NA,
     "Shen Teng, Jiang Qiming",
     "Dua koki membuka restoran di Timur Tengah, lalu perang menghancurkan rencana mereka."),
    ("Zero A.D.: The Birth of Christ", "now", "Drama, Thriller", 115, 40000, "13+", 0, NA,
     "Deva Cassel, Jim Caviezel, Sam Worthington, Ben Mendelsohn",
     "Maria berjuang melindungi bayinya dari ancaman Raja Herodes."),
    ("Jumanji: Open World", "soon", "Petualangan, Komedi", 126, 45000, "13+", 0, "Jake Kasdan",
     "Dwayne Johnson, Kevin Hart, Karen Gillan, Jack Black",
     "Jumanji keluar dari permainan dan membawa kekacauan ke dunia nyata. Tayang 30 Desember 2026."),
    ("Beneran Horor", "soon", "Komedi, Horor", 90, 35000, "13+", 0, NA, "Bucek Depp, Opie Kumis",
     "Kru film di pulau terpencil tanpa sadar merekrut hantu asli. Tayang 31 Desember 2026."),
    ("The Beekeeper 2", "soon", "Aksi", 110, 45000, "17+", 0, "Timo Tjahjanto",
     "Jason Statham, Jeremy Irons, Pom Klementieff",
     "Adam Clay kembali terseret dalam konflik berbahaya. Tayang 13 Januari 2027."),
    ("Zona Merah", "soon", "Horor, Aksi", 100, 40000, "17+", 0, "Sidharta Tata, Fajar Martha Santosa",
     "Aghniny Haque, Devano Danendra, Lukman Sardi, Luna Maya",
     "Wabah zombie melanda Kota Rimbalaya. Tayang 14 Januari 2027."),
    ("Berbagi Suami 2.0", "soon", "Drama", 100, 40000, "17+", 0, "Nia Dinata",
     "Olga Lydia, Tara Basro, Atiqah Hasiholan",
     "Kisah baru tentang perempuan dan poligami. Tayang 21 Januari 2027."),
    ("Merah Sebelum Fajar", "soon", "Drama", 100, 40000, "13+", 0, "Garin Nugroho",
     "Nicholas Saputra, Laura Basuki, Bront Palarae",
     "Drama terbaru karya Garin Nugroho. Tayang 21 Januari 2027."),
]


def main():
    with make_session_factory(config.DATABASE_URL)() as session:
        repo = Repository(session)
        service = FilmService(repo)
        existing = {f.title: f.id for f in service.all()}
        for i, (title, status, genre, duration, price, age, rating, director, cast, synopsis) in enumerate(FILMS):
            slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
            service.save(dict(title=title, status=status, genre=genre, duration=duration, price=price, age=age,
                              rating=rating, director=director, cast=cast, synopsis=synopsis,
                              poster=f"/posters/{slug}.jpg", cinemas=list(CINEMAS), times=list(TIMES[i % 3]),
                              studios=[["Studio 1", "Studio 2"], ["Studio 2"], ["Studio 1", "Studio 3"]][i % 3]),
                         existing.get(title))
        # Film contoh: hapus, kecuali yang sudah punya transaksi
        for film in service.all():
            if film.title in CONTOH:
                if repo.film_has_schedule(film.id):
                    film.status = "soon"
                    repo.commit()
                else:
                    service.delete(film.id)
        print(f"Selesai: {len(FILMS)} film tersimpan.")


if __name__ == "__main__":
    main()
