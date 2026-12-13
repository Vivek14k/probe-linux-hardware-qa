from app.models import MemoryInfo


def parse_meminfo(raw: str) -> MemoryInfo:
    values: dict[str, int] = {}
    for line in raw.splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[1].isdigit():
            values[parts[0].rstrip(":")] = int(parts[1]) * 1024
    return MemoryInfo(
        installed_bytes=values.get("MemTotal"),
        used_bytes=_used_bytes(values),
        available_bytes=values.get("MemAvailable"),
    )


def _used_bytes(values: dict[str, int]) -> int | None:
    total = values.get("MemTotal")
    available = values.get("MemAvailable")
    if total is None or available is None:
        return None
    used = total - available
    return used if used >= 0 else None
