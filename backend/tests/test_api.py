import datetime as dt

from tests.conftest import FILM, login

TOMORROW = (dt.date.today() + dt.timedelta(days=1)).isoformat()


def booking(film_id, **changes):
    return {"film_id": film_id, "cinema": "Cinema A", "date": TOMORROW, "time": "23:59",
            "seats": ["A1", "A2"], "method": "QRIS", **changes}


def test_crud_film(client, admin, film_id):
    r = client.put(f"/api/films/{film_id}", json={**FILM, "price": 50000, "times": ["20:00", "23:59"]}, headers=admin)
    assert r.status_code == 200 and r.json()["price"] == 50000
    assert client.get(f"/api/films/{film_id}").json()["times"] == ["20:00", "23:59"]
    assert client.delete(f"/api/films/{film_id}", headers=admin).status_code == 204
    assert client.get(f"/api/films/{film_id}").status_code == 404


def test_validasi_duplikat_dan_hak_akses(client, admin, user, film_id):
    assert client.post("/api/films", json={**FILM, "title": ""}, headers=admin).status_code == 422
    assert client.post("/api/films", json={**FILM, "price": "mahal"}, headers=admin).status_code == 422
    assert client.post("/api/films", json={**FILM, "rating": 11}, headers=admin).status_code == 422
    assert client.post("/api/films", json=FILM, headers=admin).status_code == 409
    assert client.post("/api/films", json=FILM, headers=user).status_code == 403
    assert client.post("/api/films", json=FILM).status_code == 401


def test_booking_dan_kursi_ganda(client, user, film_id):
    r = client.post("/api/bookings", json=booking(film_id), headers=user)
    assert r.status_code == 201 and r.json()["total"] == 80000
    again = client.post("/api/bookings", json=booking(film_id, seats=["A2"]), headers=user)
    assert again.status_code == 409 and again.json()["error"] == "SEAT_TAKEN"
    params = {"film_id": film_id, "cinema": "Cinema A", "date": TOMORROW, "time": "23:59"}
    assert client.get("/api/seats", params=params).json() == ["A1", "A2"]


def test_aturan_bisnis(client, user, film_id):
    for bad in ({"seats": ["Z9"]}, {"date": "2020-01-01"}, {"time": "01:00"}):
        assert client.post("/api/bookings", json=booking(film_id, **bad), headers=user).status_code == 400


def test_tiket_orang_lain_tersembunyi(client, user, film_id):
    token = client.post("/api/bookings", json=booking(film_id), headers=user).json()["token"]
    client.post("/api/auth/register", json={"name": "Sari", "email": "sari@uji.com", "password": "password123"})
    assert client.get(f"/api/bookings/{token}", headers=login(client, "sari@uji.com")).status_code == 404


def test_ulasan_laporan_dan_audit(client, admin, user, film_id):
    r = client.post(f"/api/films/{film_id}/reviews", json={"content": "Cerita sahabat di pesisir sangat bagus"}, headers=user)
    assert r.status_code == 201 and r.json()["is_fallback"] is True
    client.post("/api/bookings", json=booking(film_id), headers=user)
    assert client.get("/api/reports/summary", headers=admin).json()["revenue"] == 80000
    client.get("/api/films/999")
    stats = client.get("/api/audit-logs/stats", headers=admin).json()
    assert stats["by_status"]["404"] == 1 and stats["unique_ips"] == 1


def test_admin_tidak_bisa_memesan_dan_tiket_per_akun(client, admin, user, film_id):
    assert client.get("/api/bookings", headers=admin).status_code == 403
    assert client.post("/api/bookings", json=booking(film_id), headers=admin).status_code == 403
    assert client.post("/api/bookings", json=booking(film_id), headers=user).status_code == 201
    client.post("/api/auth/register", json={"name": "Sari", "email": "sari@uji.com", "password": "password123"})
    other = login(client, "sari@uji.com")
    assert client.get("/api/bookings", headers=other).json() == []
    assert client.post("/api/bookings", json=booking(film_id), headers=other).status_code == 409
    assert client.get("/api/admin/overview", headers=admin).json()["sold"] >= 1


def test_kursi_tidak_bisa_dijual_dua_kali_di_studio_dan_jam_sama(client, admin, user, film_id):
    other_film = client.post("/api/films", json={**FILM, "title": "Film Lain"}, headers=admin).json()["id"]
    assert client.post("/api/bookings", json=booking(film_id), headers=user).status_code == 201
    client.post("/api/auth/register", json={"name": "Sari", "email": "sari@uji.com", "password": "password123"})
    other = login(client, "sari@uji.com")
    for target in (film_id, other_film):
        assert client.post("/api/bookings", json=booking(target), headers=other).status_code == 409
