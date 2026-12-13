from datetime import datetime, timezone
from time import perf_counter

from app.models import Evidence
from app.parsers.lspci import parse_lspci
from app.tools.executor import Executor


def collect_gpu(executor: Executor) -> Evidence:
    started = datetime.now(timezone.utc)
    clock = perf_counter()
    ok, raw, stderr = executor.run(("lspci", "-nn"))
    data = parse_lspci(raw) if ok else []
    return Evidence(
        id="",
        tool="gpu_info",
        source="argv: lspci -nn",
        started_at=started,
        duration_ms=int((perf_counter() - clock) * 1000),
        ok=ok,
        data=data,
        warnings=[stderr] if stderr else [],
    )
