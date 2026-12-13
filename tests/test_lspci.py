from pathlib import Path

from app.parsers.lspci import parse_lspci


def test_lspci_vendor_mapping() -> None:
    raw = (Path("fixtures") / "lspci_ubuntu.txt").read_text(encoding="utf-8")
    gpu = parse_lspci(raw)[0]
    assert gpu.vendor == "Intel"


def test_lspci_pci_id() -> None:
    raw = (Path("fixtures") / "lspci_ubuntu.txt").read_text(encoding="utf-8")
    gpu = parse_lspci(raw)[0]
    assert gpu.pci_id == "8086:1234"


def test_lspci_unknown_vendor_not_guessed() -> None:
    gpu = parse_lspci("00:02.0 VGA compatible controller [0300]: Cirrus Logic [1234:5678]")
    assert gpu[0].vendor == "Unknown"


def test_lspci_empty() -> None:
    assert parse_lspci("") == []
