from pathlib import Path

from app.parsers.lsblk import parse_lsblk


def test_lsblk_nvme_kind() -> None:
    raw = (Path("fixtures") / "lsblk_ubuntu.json").read_text(encoding="utf-8")
    devices = parse_lsblk(raw)
    assert devices[0].kind == "nvme"


def test_lsblk_parent_and_child() -> None:
    raw = (Path("fixtures") / "lsblk_ubuntu.json").read_text(encoding="utf-8")
    devices = parse_lsblk(raw)
    assert len(devices) == 2


def test_lsblk_mountpoint() -> None:
    raw = (Path("fixtures") / "lsblk_ubuntu.json").read_text(encoding="utf-8")
    devices = parse_lsblk(raw)
    assert devices[1].mountpoints == ["/"]


def test_lsblk_invalid_json() -> None:
    assert parse_lsblk("not json") == []
