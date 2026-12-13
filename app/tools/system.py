import glob
import platform
from datetime import datetime, timezone
from time import perf_counter

from app.models import Evidence, OsInfo
from app.parsers.osrelease import parse_os_release
from app.tools.executor import Executor


def collect_system(executor: Executor) -> Evidence:
    started = datetime.now(timezone.utc)
    clock = perf_counter()
    ok, os_raw, os_error = executor.read_file("/etc/os-release")
    name, version = parse_os_release(os_raw) if ok else (None, None)

    kernel_ok, uname_raw, kernel_error = executor.run(("uname", "-r"))
    kernel = uname_raw.strip() if kernel_ok else platform.release()

    uptime_ok, uptime_raw, uptime_error = executor.read_file("/proc/uptime")
    uptime = _uptime(uptime_raw) if uptime_ok else None
    version_ok, version_raw, version_warning = executor.read_file("/proc/version")
    hints = version_raw.lower() if version_ok else ""
    wsl = "microsoft" in hints
    container = _container_detected(hints)
    data = OsInfo(
        name=name,
        version=version,
        kernel=kernel,
        uptime_seconds=uptime,
        container=container,
        wsl=wsl,
    )
    warnings = [
        warning for warning in (os_error, kernel_error, uptime_error, version_warning) if warning
    ]
    return Evidence(
        id="",
        tool="system_info",
        source="file: /etc/os-release",
        started_at=started,
        duration_ms=int((perf_counter() - clock) * 1000),
        ok=ok or kernel_ok,
        data=data,
        warnings=warnings,
    )


def _uptime(raw: str) -> int | None:
    try:
        return int(float(raw.split()[0]))
    except (ValueError, IndexError):
        return None


def _container_detected(hints: str) -> bool:
    if hints:
        return "docker" in hints or "container" in hints or "kubepods" in hints
    return bool(glob.glob("/.dockerenv"))
