from datetime import datetime, timezone
from time import perf_counter

from app.models import Evidence, StorageDevice
from app.parsers.lsblk import parse_lsblk
from app.tools.executor import Executor


def collect_storage(executor: Executor) -> Evidence:
    started = datetime.now(timezone.utc)
    clock = perf_counter()
    ok, raw, stderr = executor.run(
        (
            "lsblk",
            "-J",
            "-o",
            "NAME,SIZE,TYPE,FSTYPE,ROTA,TRAN,MODEL,SERIAL,MOUNTPOINT",
        )
    )
    data = parse_lsblk(raw) if ok else []
    if not ok:
        source = "file: /proc/partitions"
        fallback_ok, raw, fallback_error = executor.read_file("/proc/partitions")
        ok = fallback_ok
        data = _parse_partitions(raw) if fallback_ok else []
        if fallback_error:
            stderr = fallback_error
    else:
        source = "argv: lsblk -J"
    return Evidence(
        id="",
        tool="storage_info",
        source=source,
        started_at=started,
        duration_ms=int((perf_counter() - clock) * 1000),
        ok=ok,
        data=data,
        warnings=[stderr] if stderr else [],
        redacted_fields=["serial"],
    )


def _parse_partitions(raw: str) -> list[StorageDevice]:
    devices: list[StorageDevice] = []
    lines = raw.splitlines()
    for line in lines[2:]:
        fields = line.split()
        if len(fields) >= 4:
            try:
                size = int(fields[3]) * 1024
            except ValueError:
                size = None
            devices.append(StorageDevice(name=fields[3], size_bytes=size, kind="unknown"))
    return devices
