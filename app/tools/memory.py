import os
from datetime import datetime, timezone
from time import perf_counter

from app.models import Evidence, MemoryInfo
from app.parsers.dmidecode import parse_dmidecode
from app.parsers.meminfo import parse_meminfo
from app.tools.executor import Executor


def collect_memory(executor: Executor, allow_root_tools: bool = False) -> Evidence:
    started = datetime.now(timezone.utc)
    clock = perf_counter()
    warnings: list[str] = []

    ok, mem_raw, stderr = executor.run(("free", "-b"))
    if ok:
        meminfo = _memory_from_free(mem_raw)
        source = "argv: free -b"
    else:
        ok, mem_raw, stderr = executor.read_file("/proc/meminfo")
        meminfo = parse_meminfo(mem_raw) if ok else MemoryInfo()
        source = "file: /proc/meminfo"
    if stderr:
        warnings.append(stderr)

    geteuid = getattr(os, "geteuid", None)
    effective_uid = geteuid() if callable(geteuid) else 0
    meminfo.slots_requires_root = effective_uid != 0 and not allow_root_tools
    if allow_root_tools or effective_uid == 0:
        argv = (
            ("sudo", "-n", "dmidecode", "-t", "memory")
            if allow_root_tools
            else ("dmidecode", "-t", "memory")
        )
        dmi_ok, dmi_raw, dmi_stderr = executor.run(argv)
        if dmi_ok:
            slots, total, maximum = parse_dmidecode(dmi_raw)
            meminfo.slots = slots
            meminfo.slots_total = total
            meminfo.max_capacity_bytes = maximum
            meminfo.slots_requires_root = False
        elif dmi_stderr:
            warnings.append(dmi_stderr)
    elif meminfo.slots_requires_root:
        warnings.append("Memory slot details require DMI table access")

    return Evidence(
        id="",
        tool="memory_info",
        source=source,
        started_at=started,
        duration_ms=int((perf_counter() - clock) * 1000),
        ok=ok,
        requires_root=meminfo.slots_requires_root,
        data=meminfo,
        warnings=warnings,
    )


def _memory_from_free(raw: str) -> MemoryInfo:
    lines = raw.splitlines()
    for line in lines:
        fields = line.split()
        if fields and fields[0].lower() == "mem:" and len(fields) >= 7:
            try:
                return MemoryInfo(
                    installed_bytes=int(fields[1]),
                    used_bytes=int(fields[2]),
                    available_bytes=int(fields[6]),
                )
            except (ValueError, IndexError):
                return MemoryInfo()
    return MemoryInfo()
