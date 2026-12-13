import json
from typing import Any

from app.models import StorageDevice


def parse_lsblk(raw: str) -> list[StorageDevice]:
    try:
        payload: dict[str, Any] = json.loads(raw)
    except json.JSONDecodeError:
        return []
    devices: list[StorageDevice] = []
    for item in payload.get("blockdevices", []):
        if not isinstance(item, dict):
            continue
        name = str(item.get("name") or "")
        if not name:
            continue
        kind = _kind(item)
        devices.append(
            StorageDevice(
                name=name,
                size_bytes=_bytes(item.get("size")),
                kind=kind,
                transport=item.get("tran"),
                model=_clean(item.get("model")),
                mountpoints=_mountpoints(item),
            )
        )
        for child in item.get("children", []) or []:
            if not isinstance(child, dict):
                continue
            child_name = str(child.get("name") or "")
            if child_name:
                devices.append(
                    StorageDevice(
                        name=child_name,
                        size_bytes=_bytes(child.get("size")),
                        kind=_kind(child),
                        transport=child.get("tran"),
                        model=_clean(child.get("model")),
                        mountpoints=_mountpoints(child),
                    )
                )
    return devices


def _kind(item: dict[str, Any]) -> str:
    name = str(item.get("name") or "").lower()
    transport = str(item.get("tran") or "").lower()
    if transport == "nvme" or name.startswith("nvme"):
        return "nvme"
    if str(item.get("rota")) == "0":
        return "ssd"
    return "hdd"


def _bytes(value: Any) -> int | None:
    if not isinstance(value, str):
        return None
    if value.isdigit():
        return int(value)
    units = {"K": 1024, "M": 1024**2, "G": 1024**3, "T": 1024**4}
    if len(value) > 1 and value[-1].upper() in units:
        try:
            return int(float(value[:-1]) * units[value[-1].upper()])
        except ValueError:
            return None
    return None


def _clean(value: Any) -> str | None:
    if not isinstance(value, str):
        return None
    value = value.strip()
    return value or None


def _mountpoints(item: dict[str, Any]) -> list[str]:
    mountpoint = item.get("mountpoint")
    if isinstance(mountpoint, str) and mountpoint:
        return [mountpoint]
    return []
