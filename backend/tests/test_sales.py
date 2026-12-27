import datetime as dt
from types import SimpleNamespace as N
from zoneinfo import ZoneInfo

import pytest

from business_logic.reports import SalesTrendGenerator


def booking(created_utc, total):
    schedule = N(film=N(title="Film A"), cinema=N(name="Cinema A"))
    return N(created_at=created_utc, total=total, seats=[1, 2], schedule=schedule, payment=N(method="QRIS"))


class Repo:
    def all_bookings(self):
        return [booking(dt.datetime(2026, 12, 27, 2), 100), booking(dt.datetime(2026, 12, 1, 2), 50),
                booking(dt.datetime(2025, 5, 1, 2), 10)]


@pytest.mark.parametrize("period,points,revenue", [
    ("today", 24, 100), ("week", 7, 100), ("month", 31, 150), ("year", 12, 150), ("all", 2, 160)])
def test_penjualan_per_periode(period, points, revenue):
    now = dt.datetime(2026, 12, 27, 20, tzinfo=ZoneInfo("Asia/Makassar"))
    result = SalesTrendGenerator(Repo(), period, now=now).generate()
    assert (len(result["points"]), result["revenue"]) == (points, revenue)


def test_endpoint_khusus_admin_dan_validasi(client, admin, user):
    assert client.get("/api/reports/sales", headers=admin).status_code == 200
    assert client.get("/api/reports/sales", headers=user).status_code == 403
    assert client.get("/api/reports/sales?period=abad", headers=admin).status_code == 422
