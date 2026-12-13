from pathlib import Path

from app.parsers.dmidecode import parse_dmidecode


def test_dmidecode_max_capacity() -> None:
    raw = (Path("fixtures") / "dmidecode_ubuntu.txt").read_text(encoding="utf-8")
    _, _, maximum = parse_dmidecode(raw)
    assert maximum == 64 * 1024**3


def test_dmidecode_slot_count() -> None:
    raw = (Path("fixtures") / "dmidecode_ubuntu.txt").read_text(encoding="utf-8")
    _, total, _ = parse_dmidecode(raw)
    assert total == 2


def test_dmidecode_empty_slot_is_none() -> None:
    raw = (Path("fixtures") / "dmidecode_ubuntu.txt").read_text(encoding="utf-8")
    slots, _, _ = parse_dmidecode(raw)
    assert slots[1].size_bytes is None


def test_dmidecode_slot_speed() -> None:
    raw = (Path("fixtures") / "dmidecode_ubuntu.txt").read_text(encoding="utf-8")
    slots, _, _ = parse_dmidecode(raw)
    assert slots[0].speed_mts == 3200
