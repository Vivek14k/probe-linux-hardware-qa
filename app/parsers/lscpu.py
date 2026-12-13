import json
from typing import Any

from app.models import CpuInfo


def parse_lscpu(raw: str) -> CpuInfo:
    try:
        payload: dict[str, Any] = json.loads(raw)
    except json.JSONDecodeError:
        fields = {}
        for line in raw.splitlines():
            if ":" in line:
                key, value = line.split(":", 1)
                fields[key.strip()] = value.strip()
        return CpuInfo(
            model_name=fields.get("Model name") or fields.get("Hardware") or fields.get("Model"),
            cores=_positive_int(
                fields.get("CPU(s)")
                if "Core(s) per socket" not in fields
                else fields.get("Core(s) per socket")
            ),
            threads=_positive_int(fields.get("CPU(s)")),
            base_mhz=_mhz(fields.get("CPU max MHz") or fields.get("CPU MHz")),
            max_mhz=_mhz(fields.get("CPU max MHz")),
            architecture=fields.get("Architecture"),
        )

    data: dict[str, str] = {}
    for item in payload.get("lscpu", []):
        if isinstance(item, dict) and isinstance(item.get("field"), str):
            data[item["field"].rstrip(":")] = str(item.get("data") or "")
    cores_per_socket = _positive_int(data.get("Core(s) per socket"))
    sockets = _positive_int(data.get("Socket(s)"))
    cores = (
        cores_per_socket * sockets
        if cores_per_socket and sockets
        else _positive_int(data.get("CPU(s)"))
    )
    return CpuInfo(
        model_name=data.get("Model name") or data.get("Hardware") or data.get("Model"),
        cores=cores,
        threads=_positive_int(data.get("CPU(s)")),
        base_mhz=_mhz(data.get("CPU MHz")),
        max_mhz=_mhz(data.get("CPU max MHz")),
        architecture=data.get("Architecture"),
        flags=[value for value in data.get("Flags", "").split()[:16]],
    )


def _positive_int(value: str | None) -> int | None:
    if not value:
        return None
    try:
        parsed = int(value.split()[0])
        return parsed if parsed > 0 else None
    except (ValueError, IndexError):
        return None


def _mhz(value: str | None) -> int | None:
    if not value:
        return None
    try:
        return int(float(value))
    except ValueError:
        return None
