from datetime import datetime, timezone

from app.agent.session import EvidenceSession
from app.models import CpuInfo, Evidence


def evidence(tool: str) -> Evidence:
    return Evidence(
        id="E1",
        tool=tool,
        source="fixture",
        started_at=datetime.now(timezone.utc),
        duration_ms=1,
        ok=True,
        data=CpuInfo(),
    )


def test_session_cache_put_get() -> None:
    session = EvidenceSession()
    item = evidence("cpu_info")
    session.put(item)
    assert session.get("cpu_info") is item


def test_session_cache_miss() -> None:
    session = EvidenceSession()
    assert session.get("gpu_info") is None


def test_session_cache_clear() -> None:
    session = EvidenceSession()
    session.put(evidence("cpu_info"))
    session.clear()
    assert session.get("cpu_info") is None
