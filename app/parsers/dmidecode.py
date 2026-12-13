from app.models import MemorySlot


def parse_dmidecode(raw: str) -> tuple[list[MemorySlot], int | None, int | None]:
    slots: list[MemorySlot] = []
    slots_total: int | None = None
    max_capacity: int | None = None
    current_bank: dict[str, str] = {}

    for line in raw.splitlines():
        stripped = line.strip()
        if stripped.startswith("Maximum Capacity:"):
            max_capacity = _capacity_bytes(stripped.split(":", 1)[1].strip())
        elif stripped.startswith("Number Of Devices:"):
            try:
                slots_total = int(stripped.split(":", 1)[1].strip())
            except ValueError:
                pass
        elif stripped.startswith("Locator:"):
            if current_bank:
                slots.append(_slot(current_bank))
            current_bank = {"bank": stripped.split(":", 1)[1].strip()}
        elif current_bank and ":" in stripped:
            key, value = stripped.split(":", 1)
            current_bank[key.strip()] = value.strip()
    if current_bank:
        slots.append(_slot(current_bank))
    return slots, slots_total, max_capacity


def _slot(values: dict[str, str]) -> MemorySlot:
    size_text = values.get("Size", "")
    size = None if "No Module Installed" in size_text else _capacity_bytes(size_text)
    speed = None
    if "Configured Memory Speed" in values:
        try:
            speed = int(values["Configured Memory Speed"].split()[0])
        except (ValueError, IndexError):
            pass
    return MemorySlot(
        bank=values.get("bank", "Unknown"),
        size_bytes=size,
        type=values.get("Type") if values.get("Type") != "Unknown" else None,
        speed_mts=speed,
    )


def _capacity_bytes(value: str) -> int | None:
    parts = value.strip().split()
    if len(parts) < 2:
        return None
    try:
        amount = float(parts[0])
    except ValueError:
        return None
    unit = parts[1].upper()
    factors = {"B": 1, "KB": 1024, "MB": 1024**2, "GB": 1024**3, "TB": 1024**4}
    factor = factors.get(unit)
    return int(amount * factor) if factor else None
