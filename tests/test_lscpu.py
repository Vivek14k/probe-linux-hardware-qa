from pathlib import Path

from app.parsers.lscpu import parse_lscpu


def fixture(name: str) -> str:
    return (Path("fixtures") / name).read_text(encoding="utf-8")


def test_lscpu_plain_parser_model() -> None:
    cpu = parse_lscpu(fixture("lscpu_ubuntu.txt"))
    assert cpu.model_name == "Test CPU 8 Core"


def test_lscpu_plain_parser_threads() -> None:
    cpu = parse_lscpu(fixture("lscpu_ubuntu.txt"))
    assert cpu.threads == 8


def test_lscpu_plain_parser_cores() -> None:
    cpu = parse_lscpu(fixture("lscpu_ubuntu.txt"))
    assert cpu.cores == 4


def test_lscpu_plain_parser_max_mhz() -> None:
    cpu = parse_lscpu(fixture("lscpu_ubuntu.txt"))
    assert cpu.max_mhz == 4200


def test_lscpu_plain_parser_architecture() -> None:
    cpu = parse_lscpu(fixture("lscpu_ubuntu.txt"))
    assert cpu.architecture == "x86_64"


def test_lscpu_json_parser() -> None:
    raw = '{"lscpu":[{"field":"Model name:","data":"ARM Test"},{"field":"CPU(s):","data":"16"},{"field":"Architecture:","data":"aarch64"}]}'
    cpu = parse_lscpu(raw)
    assert cpu.model_name == "ARM Test"
    assert cpu.threads == 16
    assert cpu.architecture == "aarch64"


def test_lscpu_empty_is_typed() -> None:
    cpu = parse_lscpu("")
    assert cpu.model_name is None
    assert cpu.cores is None
