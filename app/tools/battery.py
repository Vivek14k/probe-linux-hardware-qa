from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter

from app.models import BatteryInfo, Evidence
from app.tools.executor import Executor


def collect_battery(executor: Executor) -> Evidence:
    started = datetime.now(timezone.utc)
    clock = perf_counter()
    data = BatteryInfo()
    warnings: list[str] = []
    present = False

    for supply in sorted(Path("/sys/class/power_supply").glob("BAT*")):
        present = True
        if data.capacity_percent is None:
            data.capacity_percent = _read_int(executor, f"{supply}/capacity")
        if data.status is None:
            data.status = _read_text(executor, f"{supply}/status")
        if data.energy_full_wh is None:
            micro_wh = _read_int(executor, f"{supply}/energy_full")
            if micro_wh is not None:
                data.energy_full_wh = micro_wh / 1_000_000
        if data.energy_full_design_wh is None:
            micro_wh = _read_int(executor, f"{supply}/energy_full_design")
            if micro_wh is not None:
                data.energy_full_design_wh = micro_wh / 1_000_000
        if data.cycle_count is None:
            data.cycle_count = _read_int(executor, f"{supply}/cycle_count")

    data.present = present
    return Evidence(
        id="",
        tool="battery_info",
        source="directory: /sys/class/power_supply",
        started_at=started,
        duration_ms=int((perf_counter() - clock) * 1000),
        ok=True,
        data=data,
        warnings=warnings,
    )


def _read_int(executor: Executor, path: str) -> int | None:
    ok, raw, _ = executor.read_file(path)
    if not ok:
        return None
    try:
        return int(raw.strip())
    except ValueError:
        return None


def _read_text(executor: Executor, path: str) -> str | None:
    ok, raw, _ = executor.read_file(path)
    if not ok:
        return None
    text = raw.strip()
    return text or None
