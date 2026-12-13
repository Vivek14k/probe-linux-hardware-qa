from app.models import GpuInfo


VENDOR_NAMES = {
    "8086": "Intel",
    "1002": "AMD",
    "10de": "NVIDIA",
}


def parse_lspci(raw: str) -> list[GpuInfo]:
    devices: list[GpuInfo] = []
    for line in raw.splitlines():
        lowered = line.lower()
        if "vga compatible controller" not in lowered and "3d controller" not in lowered:
            continue
        pci_id = _pci_id(line)
        vendor_id = pci_id.split(":")[0].lower() if pci_id else ""
        name = line.split(":", 2)[-1].strip() if ":" in line else line.strip()
        devices.append(
            GpuInfo(
                vendor=VENDOR_NAMES.get(vendor_id, "Unknown"),
                model=name if name else None,
                pci_id=pci_id,
            )
        )
    return devices


def _pci_id(line: str) -> str | None:
    for token in line.replace("[", " ").replace("]", " ").split():
        if ":" in token:
            pieces = token.strip("[]").lower()
            if len(pieces) == 9 and pieces.count(":") == 1:
                return pieces
    return None
