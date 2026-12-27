"""AI Evaluator: kontrak abstrak, adapter vendor tiruan, dan output tervalidasi."""
import json
import re
from abc import ABC, abstractmethod
from typing import Literal

from pydantic import BaseModel, Field


class GradingSummary(BaseModel):
    grade: Literal["A", "B", "C", "D"]
    similarity_score: float = Field(ge=0.0, le=1.0)
    notes: str
    is_fallback: bool = False


class IAIEvaluator(ABC):
    @abstractmethod
    def evaluate(self, review: str, reference: str) -> GradingSummary:
        """Nilai ulasan terhadap sinopsis. Hasil selalu GradingSummary yang valid."""


def _similarity(a: str, b: str) -> float:
    words = lambda text: set(re.findall(r"\w{4,}", text.lower()))
    x, y = words(a), words(b)
    return round(len(x & y) / len(x), 2) if x else 0.0


def _grade(review: str) -> str:
    count = len(review.split())
    return "A" if count >= 30 else "B" if count >= 15 else "C" if count >= 6 else "D"


class TransientAIError(Exception):
    """Gangguan sementara, boleh dicoba ulang."""


class FakeVendorClient:
    """Meniru SDK vendor AI yang mengembalikan teks JSON. Kunci API dibaca dari env."""

    def __init__(self, api_key="", fail_mode="none"):
        self._api_key, self.fail_mode, self.calls = api_key, fail_mode, 0

    def complete(self, review: str, reference: str) -> str:
        self.calls += 1
        if self.fail_mode == "always" or (self.fail_mode == "temporary" and self.calls % 3 != 0):
            raise TransientAIError("Layanan AI sedang sibuk")
        return json.dumps({"grade": _grade(review), "similarity_score": _similarity(review, reference),
                           "notes": "Dinilai oleh simulasi AI."})


class MockAIEvaluator(IAIEvaluator):
    """Adapter: mengubah respons mentah vendor menjadi kontrak aplikasi."""

    def __init__(self, client: FakeVendorClient):
        self.client = client

    def evaluate(self, review, reference):
        return GradingSummary.model_validate_json(self.client.complete(review, reference))


class LocalRuleEvaluator(IAIEvaluator):
    """Layanan cadangan berbasis aturan lokal."""

    def evaluate(self, review, reference):
        return GradingSummary(grade=_grade(review), similarity_score=_similarity(review, reference),
                              notes="Hasil dari layanan cadangan (aturan lokal).", is_fallback=True)
