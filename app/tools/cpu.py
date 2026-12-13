from datetime import datetime, timezone
from time import perf_counter

from app.models import CpuInfo, Evidence
from app.parsers.lscpu import parse_lscpu
from app.tools.executor import Executor


def collect_cpu(executor: Executor) -> Evidence:
    started = datetime.now(timezone.utc)
    clock = perf_counter()
    ok, stdout, stderr = executor.run(("lscpu", "-J"))
    source = "argv: lscpu -J"
    if not ok:
        ok, stdout, stderr = executor.run(("lscpu",))
        source = "argv: lscpu"
    if not ok:
        ok, stdout, stderr = executor.read_file("/proc/cpuinfo")
        source = "file: /proc/cpuinfo"
    data = parse_lscpu(stdout) if ok else CpuInfo()
    warnings = [stderr] if stderr else []
    return Evidence(
        id="",
        tool="cpu_info",
        source=source,
        started_at=started,
        duration_ms=int((perf_counter() - clock) * 1000),
        ok=ok,
        data=data,
        warnings=warnings,
    )
