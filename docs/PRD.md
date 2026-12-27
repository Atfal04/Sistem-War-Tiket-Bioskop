# PRD: Sistem War Ticket Bioskop
**Latar belakang:** pembeli berebut kursi pada waktu bersamaan.
**Permasalahan:** status kursi tidak terlihat langsung dan kursi bisa terjual ganda.
**Tujuan:** pemesanan tiket dengan status kursi real-time.
**Target pengguna:** penonton bioskop dan admin.
## Functional Requirements
Daftar dan masuk; lihat film; pilih bioskop, jadwal, kursi; bayar (simulasi); tiket QR; ulasan; kelola film; monitoring; laporan dan audit log.
## Non-Functional Requirements
Sandi di-hash (bcrypt), token JWT, validasi input, CORS terbatas, kursi unik per jadwal, tampilan responsif.
## Ruang lingkup
Web (Next.js), API (FastAPI), server WebSocket, database relasional.
## Batasan
Pembayaran dan AI disimulasikan; penahanan kursi tersimpan di memori server WebSocket.
