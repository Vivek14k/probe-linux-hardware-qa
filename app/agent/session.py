from __future__ import annotations

from time import monotonic

from app.models import Evidence


class EvidenceSession:
    ttl_seconds = 300

    def __init__(self) -> None:
        self._cache: dict[str, tuple[float, Evidence]] = {}

    def get(self, name: str) -> Evidence | None:
        cached = self._cache.get(name)
        if cached is None:
            return None
        expires_at, evidence = cached
        if expires_at <= monotonic():
            del self._cache[name]
            return None
        return evidence

    def put(self, evidence: Evidence) -> None:
        self._cache[evidence.tool] = (monotonic() + self.ttl_seconds, evidence)

    def evidence(self) -> list[Evidence]:
        return [entry[1] for entry in self._cache.values()]

    def clear(self) -> None:
        self._cache.clear()
