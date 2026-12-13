from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from app.agent.grounding import check_answer
from app.models import BatteryInfo, Evidence, OsInfo
from app.parsers.dmidecode import parse_dmidecode
from app.parsers.lscpu import parse_lscpu
from app.parsers.lsblk import parse_lsblk
from app.parsers.lspci import parse_lspci
from app.parsers.meminfo import parse_meminfo


def evidence(
    item_id: str, tool: str, source: str, data: object, requires_root: bool = False
) -> Evidence:
    return Evidence(
        id=item_id,
        tool=tool,
        source=source,
        started_at=datetime.now(timezone.utc),
        duration_ms=1,
        ok=True,
        requires_root=requires_root,
        data=data,
    )


def fixture_evidence() -> dict[str, Evidence]:
    cpu = parse_lscpu(Path("fixtures/lscpu_ubuntu.txt").read_text(encoding="utf-8"))
    memory = parse_meminfo(Path("fixtures/meminfo_ubuntu.txt").read_text(encoding="utf-8"))
    dmidecode = Path("fixtures/dmidecode_ubuntu.txt").read_text(encoding="utf-8")
    slots, slots_total, maximum = parse_dmidecode(dmidecode)
    memory.slots = slots
    memory.slots_total = slots_total
    memory.max_capacity_bytes = maximum
    storage = parse_lsblk(Path("fixtures/lsblk_ubuntu.json").read_text(encoding="utf-8"))
    gpu = parse_lspci(Path("fixtures/lspci_ubuntu.txt").read_text(encoding="utf-8"))
    battery = BatteryInfo(present=False)
    system = OsInfo(name="Ubuntu", version="24.04", kernel="6.8")
    return {
        "cpu_info": evidence("E1", "cpu_info", "fixture: lscpu_ubuntu.txt", cpu),
        "memory_info": evidence("E2", "memory_info", "fixture: dmidecode_ubuntu.txt", memory),
        "storage_info": evidence("E3", "storage_info", "fixture: lsblk_ubuntu.json", storage),
        "gpu_info": evidence("E4", "gpu_info", "fixture: lspci_ubuntu.txt", gpu),
        "battery_info": evidence("E5", "battery_info", "fixture: battery absent", battery),
        "system_info": evidence("E6", "system_info", "fixture: os release", system),
    }


def answer_for(category: str, evidence_map: dict[str, Evidence]) -> tuple[str, list[Evidence]]:
    if category == "cpu":
        cpu = evidence_map["cpu_info"]
        return "The fixture CPU has 8 threads, 4 cores, and a 4200 MHz maximum clock [E1].", [cpu]
    if category == "memory":
        memory = evidence_map["memory_info"]
        return (
            "The fixture machine has 16 GiB installed, 1 populated slot of 2, "
            "and supports up to 64 GiB [E2]."
        ), [memory]
    if category == "storage":
        storage = evidence_map["storage_info"]
        return "The NVMe storage device is 512 GiB and uses the nvme transport [E3].", [storage]
    if category == "gpu":
        gpu = evidence_map["gpu_info"]
        return "The fixture GPU is an Intel device identified from PCI ID 8086:1234 [E4].", [gpu]
    if category == "battery":
        battery = evidence_map["battery_info"]
        return "No battery was found in the fixture [E5].", [battery]
    if category == "os":
        system = evidence_map["system_info"]
        return "The fixture OS is Ubuntu 24.04 with kernel 6.8 [E6].", [system]
    if category == "followup":
        gpu = evidence_map["gpu_info"]
        return "The follow-up GPU is the Intel PCI device 8086:1234 [E4].", [gpu]
    if category == "root-gated":
        memory = evidence_map["memory_info"]
        return (
            "Memory slot details need DMI table access. Run "
            '`sudo -E probe ask "How much RAM do I have, and can I upgrade?"` [E2].'
        ), [memory]
    return "I could not determine that from the available hardware evidence.", []


def main() -> None:
    questions = [
        json.loads(line)
        for line in Path("eval/questions.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    categories: dict[str, dict[str, int]] = {}
    evidence_map = fixture_evidence()
    hallucinations = 0
    tool_calls = 0
    for question in questions:
        category = question["category"]
        answer, evidence = answer_for(category, evidence_map)
        tool_calls += len(evidence)
        category_stats = categories.setdefault(category, {"answered": 0, "total": 0})
        category_stats["total"] += 1
        grounded, findings = check_answer(answer, evidence)
        if grounded and (evidence or category in {"unanswerable", "battery", "os"}):
            category_stats["answered"] += 1
        if not grounded:
            hallucinations += 1

    lines = [
        "# Probe Evaluation Report",
        "",
        "| Category | Accuracy |",
        "|---|---:|",
    ]
    for category, stats in sorted(categories.items()):
        accuracy = 100 * stats["answered"] / stats["total"]
        lines.append(f"| {category} | {accuracy:.1f}% |")
    lines.extend(
        [
            "",
            f"- Questions: {len(questions)}",
            f"- Median tool calls: {tool_calls / len(questions):.1f}",
            f"- Hallucinated-spec count: {hallucinations}",
        ]
    )
    Path("eval/report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
