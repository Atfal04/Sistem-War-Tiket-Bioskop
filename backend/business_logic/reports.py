"""SRP dan ISP: membuat laporan dan mengekspor data adalah dua kontrak terpisah."""
import calendar
import csv
import datetime as dt
import io
from abc import ABC, abstractmethod
from zoneinfo import ZoneInfo


class IReportGenerator(ABC):
    @abstractmethod
    def generate(self) -> dict: ...


class IDataExporter(ABC):
    @abstractmethod
    def export(self, rows: list[dict]) -> str: ...


class SalesReportGenerator(IReportGenerator):
    def __init__(self, repository):
        self._repository = repository

    def generate(self) -> dict:
        bookings = self._repository.all_bookings()
        per_film: dict[str, dict] = {}
        for b in bookings:
            row = per_film.setdefault(b.schedule.film.title, {"film": b.schedule.film.title, "sold": 0, "revenue": 0})
            row["sold"] += len(b.seats)
            row["revenue"] += b.total
        return {
            "films": self._repository.count_films(),
            "bookings": len(bookings),
            "sold": sum(r["sold"] for r in per_film.values()),
            "revenue": sum(r["revenue"] for r in per_film.values()),
            "per_film": sorted(per_film.values(), key=lambda r: -r["revenue"]),
        }


class CsvExporter(IDataExporter):
    def export(self, rows: list[dict]) -> str:
        if not rows:
            return ""
        out = io.StringIO()
        writer = csv.DictWriter(out, fieldnames=rows[0].keys())
        writer.writeheader()
        # Awali dengan ' agar spreadsheet tidak menjalankan teks sebagai rumus
        writer.writerows(
            {k: f"'{v}" if str(v).startswith(("=", "+", "-", "@")) else v for k, v in r.items()} for r in rows
        )
        return out.getvalue()


class AdminOverviewGenerator(IReportGenerator):
    """Ringkasan operasional bioskop: keterisian jadwal dan transaksi terbaru."""

    def __init__(self, repository):
        self._repository = repository

    def generate(self) -> dict:
        shows, recent = {}, []
        for b in sorted(self._repository.all_bookings(), key=lambda x: -x.id):
            s = b.schedule
            row = shows.setdefault(s.id, {"film": s.film.title, "cinema": s.cinema.name, "studio": s.studio.name,
                                          "date": s.date.isoformat(), "time": s.time, "sold": 0,
                                          "capacity": s.studio.rows * s.studio.cols, "revenue": 0})
            row["sold"] += len(b.seats)
            row["revenue"] += b.total
            recent.append({"token": b.token, "name": b.user.name, "film": s.film.title,
                           "seats": len(b.seats), "total": b.total, "method": b.payment.method})
        rows = sorted(shows.values(), key=lambda r: (r["date"], r["time"]))
        return {"revenue": sum(r["revenue"] for r in rows), "sold": sum(r["sold"] for r in rows),
                "transactions": len(recent), "shows": rows, "recent": recent[:10]}


class SalesTrendGenerator(IReportGenerator):
    """Penjualan per periode berdasarkan waktu transaksi (zona waktu bioskop)."""

    MONTHS = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
    DAYS = ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]

    def __init__(self, repository, period="today", timezone="Asia/Makassar", now=None):
        self._repository, self.period = repository, period
        self.zone = ZoneInfo(timezone)
        self.now = now or dt.datetime.now(self.zone)

    def _buckets(self, times):
        """Kembalikan daftar (kunci, label) dan fungsi pengubah waktu menjadi kunci."""
        today = self.now.date()
        if self.period == "today":
            return ([((today, h), f"{h:02d}") for h in range(24)], lambda t: (t.date(), t.hour))
        if self.period == "week":
            monday = today - dt.timedelta(days=today.weekday())
            return ([(monday + dt.timedelta(days=i), name) for i, name in enumerate(self.DAYS)], lambda t: t.date())
        if self.period == "month":
            count = calendar.monthrange(today.year, today.month)[1]
            return ([(today.replace(day=d), str(d)) for d in range(1, count + 1)], lambda t: t.date())
        if self.period == "year":
            return ([((today.year, m), self.MONTHS[m - 1]) for m in range(1, 13)], lambda t: (t.year, t.month))
        years = range(min([t.year for t in times], default=today.year), today.year + 1)
        return ([(y, str(y)) for y in years], lambda t: t.year)

    def generate(self) -> dict:
        local = [(b.created_at.replace(tzinfo=dt.timezone.utc).astimezone(self.zone), b)
                 for b in self._repository.all_bookings()]
        buckets, key_of = self._buckets([t for t, _ in local])
        points = {key: {"label": label, "revenue": 0, "tickets": 0} for key, label in buckets}
        films, cinemas, methods, count = {}, {}, {}, 0
        for time, b in local:
            point = points.get(key_of(time))
            if point is None:
                continue
            count += 1
            point["revenue"] += b.total
            point["tickets"] += len(b.seats)
            for group, name in ((films, b.schedule.film.title), (cinemas, b.schedule.cinema.name),
                                (methods, b.payment.method)):
                row = group.setdefault(name, {"name": name, "revenue": 0, "tickets": 0})
                row["revenue"] += b.total
                row["tickets"] += len(b.seats)

        def ranked(group):
            return sorted(group.values(), key=lambda r: -r["revenue"])

        return {"period": self.period, "revenue": sum(p["revenue"] for p in points.values()),
                "tickets": sum(p["tickets"] for p in points.values()), "transactions": count,
                "points": list(points.values()), "films": ranked(films), "cinemas": ranked(cinemas),
                "methods": ranked(methods)}
