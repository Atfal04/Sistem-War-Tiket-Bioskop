"""Timeout, retry dengan exponential backoff, fallback, dan log JSON."""
import datetime as dt
import json
import time
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import TimeoutError as FutureTimeout
from pathlib import Path

from pydantic import ValidationError

from ai_evaluator.evaluator import IAIEvaluator, TransientAIError

LOG_FILE = Path(__file__).resolve().parents[1] / "logs" / "resilience.jsonl"
_pool = ThreadPoolExecutor(max_workers=8)


class ResilientEvaluator(IAIEvaluator):
    MAX_RETRIES = 3

    def __init__(self, primary, fallback, timeout=2.0, base_delay=1.0, sleep=time.sleep, log_file=LOG_FILE):
        self.primary, self.fallback = primary, fallback
        self.timeout, self.base_delay, self.sleep, self.log_file = timeout, base_delay, sleep, Path(log_file)

    def _log(self, attempt, status, error=None, fallback=False):
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
        record = {"timestamp": dt.datetime.now(dt.timezone.utc).isoformat(), "service": "ai_evaluator",
                  "attempt": attempt, "status": status, "error": error, "fallback_active": fallback}
        with self.log_file.open("a", encoding="utf-8") as file:
            file.write(json.dumps(record) + "\n")

    def evaluate(self, review, reference):
        for attempt in range(1, self.MAX_RETRIES + 2):  # 1 percobaan awal + 3 retry
            try:
                result = _pool.submit(self.primary.evaluate, review, reference).result(timeout=self.timeout)
                self._log(attempt, "success")
                return result
            except (TransientAIError, FutureTimeout) as error:
                self._log(attempt, "failed", type(error).__name__)
                if attempt <= self.MAX_RETRIES:
                    self.sleep(self.base_delay * 2 ** (attempt - 1))  # 1, 2, 4 detik
            except ValidationError:
                self._log(attempt, "invalid_output", "ValidationError")
                break  # output salah format tidak perlu dicoba ulang
        self._log(attempt, "fallback", fallback=True)
        return self.fallback.evaluate(review, reference)
