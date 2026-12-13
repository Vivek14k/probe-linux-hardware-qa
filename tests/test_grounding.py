from datetime import datetime, timezone

from app.agent.grounding import check_answer
from app.models import CpuInfo, Evidence, MemoryInfo


def evidence(tool: str, data: object) -> Evidence:
    return Evidence(
        id="E1",
        tool=tool,
        source="fixture",
        started_at=datetime.now(timezone.utc),
        duration_ms=1,
        ok=True,
        data=data,
    )


def test_valid_citation() -> None:
    item = evidence("cpu_info", CpuInfo(cores=8))
    ok, findings = check_answer("I found 8 cores [E1].", [item])
    assert ok is True
    assert findings == []


def test_missing_citation() -> None:
    item = evidence("cpu_info", CpuInfo(cores=8))
    ok, findings = check_answer("I found 8 cores.", [item])
    assert ok is True


def test_unknown_citation_fails() -> None:
    item = evidence("cpu_info", CpuInfo(cores=8))
    ok, findings = check_answer("I found 8 cores [E99].", [item])
    assert ok is False


def test_memory_gib_claim_verified() -> None:
    item = evidence("memory_info", MemoryInfo(installed_bytes=16 * 1024**3))
    ok, findings = check_answer("You have 16 GiB installed [E1].", [item])
    assert ok is True
    assert findings == []


def test_mhz_claim_verified_from_evidence() -> None:
    item = evidence("cpu_info", CpuInfo(max_mhz=4200))
    ok, _ = check_answer("The max speed is 4200 MHz [E1].", [item])
    assert ok is True
