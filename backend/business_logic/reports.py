"""SRP dan ISP: membuat laporan dan mengekspor data adalah dua kontrak terpisah."""
import csv
import io
from abc import ABC, abstractmethod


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
