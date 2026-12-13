from pathlib import Path

from app.parsers.meminfo import parse_meminfo


def test_meminfo_installed_bytes() -> None:
    raw = (Path("fixtures") / "meminfo_ubuntu.txt").read_text(encoding="utf-8")
    memory = parse_meminfo(raw)
    assert memory.installed_bytes == 16384000 * 1024


def test_meminfo_available_bytes() -> None:
    raw = (Path("fixtures") / "meminfo_ubuntu.txt").read_text(encoding="utf-8")
    memory = parse_meminfo(raw)
    assert memory.available_bytes == 8192000 * 1024


def test_meminfo_used_bytes() -> None:
    raw = (Path("fixtures") / "meminfo_ubuntu.txt").read_text(encoding="utf-8")
    memory = parse_meminfo(raw)
    assert memory.used_bytes == 8192000 * 1024


def test_meminfo_empty() -> None:
    memory = parse_meminfo("")
    assert memory.installed_bytes is None
    assert memory.used_bytes is None
