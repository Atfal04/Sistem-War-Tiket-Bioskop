"""Materi 1: namedtuple, interface, Counter, defaultdict, dan set."""
from abc import ABC, abstractmethod
from collections import Counter, defaultdict, namedtuple

LogEntry = namedtuple("LogEntry", ["ip_address", "endpoint", "status_code"])


class ILogTracker(ABC):
    @abstractmethod
    def record_log(self, entry: LogEntry) -> None: ...

    @abstractmethod
    def get_frequency_by_status(self) -> dict[int, int]: ...


class MemoryLogTracker(ILogTracker):
    def __init__(self):
        self.status_count = Counter()
        self.endpoints_by_status = defaultdict(list)
        self.unique_ips = set()
        self.history: list[LogEntry] = []

    def record_log(self, entry):
        self.status_count[entry.status_code] += 1
        self.endpoints_by_status[entry.status_code].append(entry.endpoint)
        self.unique_ips.add(entry.ip_address)
        self.history.append(entry)

    def get_frequency_by_status(self):
        return dict(self.status_count)

    def summary(self):
        return {"total": len(self.history), "by_status": self.get_frequency_by_status(),
                "endpoints_by_status": {k: sorted(set(v)) for k, v in self.endpoints_by_status.items()},
                "unique_ips": len(self.unique_ips)}
