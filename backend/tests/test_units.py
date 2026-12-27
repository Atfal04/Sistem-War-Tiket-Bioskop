import json

import pytest
from pydantic import ValidationError
from sqlalchemy import select

from ai_evaluator.evaluator import (FakeVendorClient, GradingSummary, IAIEvaluator, LocalRuleEvaluator,
                                    MockAIEvaluator, TransientAIError)
from audit_log.tracker import LogEntry, MemoryLogTracker
from business_logic.payments import default_payments
from business_logic.reports import CsvExporter
from data_access.database import Base, make_session_factory
from data_access.repository import DuplicateError, Repository
from models.entities import Booking
from retry_fallback.resilient import ResilientEvaluator


def test_audit_log():
    tracker = MemoryLogTracker()
    for code in (200, 200, 404, 500):
        tracker.record_log(LogEntry("1.1.1.1", "GET /x", code))
    assert tracker.get_frequency_by_status() == {200: 2, 404: 1, 500: 1}
    assert tracker.summary()["unique_ips"] == 1
    with pytest.raises(AttributeError):  # immutable
        tracker.history[0].status_code = 201


@pytest.mark.parametrize("method", default_payments().values())
def test_semua_pembayaran_memenuhi_kontrak(method):
    assert method.pay(1000).startswith(method.prefix)
    with pytest.raises(ValueError):
        method.pay(0)


def test_output_ai_tidak_valid_ditolak():
    with pytest.raises(ValidationError):
        GradingSummary(grade="E", similarity_score=2, notes="")


class Flaky(IAIEvaluator):
    def __init__(self, failures):
        self.failures, self.calls = failures, 0

    def evaluate(self, review, reference):
        self.calls += 1
        if self.calls <= self.failures:
            raise TransientAIError()
        return MockAIEvaluator(FakeVendorClient()).evaluate(review, reference)


@pytest.mark.parametrize("failures,calls,delays,fallback", [
    (0, 1, [], False), (2, 3, [1, 2], False), (9, 4, [1, 2, 4], True)])
def test_retry_dan_fallback(tmp_path, failures, calls, delays, fallback):
    primary, slept = Flaky(failures), []
    service = ResilientEvaluator(primary, LocalRuleEvaluator(), sleep=slept.append, log_file=tmp_path / "log.jsonl")
    result = service.evaluate("ulasan film yang bagus", "sinopsis film")
    assert (primary.calls, slept, result.is_fallback) == (calls, delays, fallback)
    last = json.loads((tmp_path / "log.jsonl").read_text().splitlines()[-1])
    assert last["fallback_active"] is fallback


def test_ekspor_csv_aman_dari_rumus():
    assert "'=1+1" in CsvExporter().export([{"film": "=1+1"}])


def test_foreign_key_ditolak(tmp_path):
    sessions = make_session_factory(f"sqlite:///{tmp_path}/fk.db")
    Base.metadata.create_all(sessions.kw["bind"])
    with sessions() as s, pytest.raises(DuplicateError):
        Repository(s).save(Booking(token="x", user_id=99, schedule_id=99, total=1))
