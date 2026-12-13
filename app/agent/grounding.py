import re
from typing import Iterable

from app.models import Evidence


CLAIM_PATTERN = re.compile(
    r"\b\d+(?:\.\d)?\s*(?:GB|GiB|TB|TiB|MHz|GHz|%|slots?|threads?|cores?)\b",
    re.IGNORECASE,
)


def check_answer(answer: str, evidence: Iterable[Evidence]) -> tuple[bool, list[str]]:
    findings: list[str] = []
    evidence_list = list(evidence)
    evidence_by_id = {item.id: item for item in evidence_list}

    cited = set(re.findall(r"\[E\d+\]", answer))
    for citation in cited:
        evidence_id = citation.strip("[]")
        if evidence_id not in evidence_by_id:
            findings.append(f"citation {citation} has no evidence record")

    evidence_text = " ".join(_evidence_text(item) for item in evidence_list).lower()

    for claim in CLAIM_PATTERN.findall(answer):
        number = re.match(r"\d+(?:\.\d)?", claim)
        unit = claim[len(number.group(0) if number else "") :].strip().lower() if number else ""
        if number and unit:
            normalized = re.sub(r"\s+", "", claim).lower()
            candidates = {normalized, number.group(0)}
            if not any(candidate in evidence_text for candidate in candidates):
                findings.append(f"unverified numeric claim: {claim}")
    return not findings, findings


def _evidence_text(item: Evidence) -> str:
    text = item.data.model_dump_json() if hasattr(item.data, "model_dump_json") else str(item.data)
    data = item.data
    additions: list[str] = []
    for attribute in ("installed_bytes", "used_bytes", "available_bytes", "max_capacity_bytes"):
        value = getattr(data, attribute, None)
        if isinstance(value, int):
            gib = value / (1024**3)
            additions.append(f"{gib:g} gib")
            additions.append(f"{gib:g} gb")
    for attribute in ("cores", "threads", "base_mhz", "max_mhz"):
        value = getattr(data, attribute, None)
        if isinstance(value, int):
            additions.append(str(value))
    if getattr(data, "slots_total", None) is not None:
        additions.append(str(data.slots_total))
    if getattr(data, "capacity_percent", None) is not None:
        additions.append(f"{data.capacity_percent} %")
    if isinstance(data, list):
        for device in data:
            size = getattr(device, "size_bytes", None)
            if isinstance(size, int):
                gib = size / (1024**3)
                additions.append(f"{gib:g} gib")
                additions.append(f"{gib:g} gb")
    return text + " " + " ".join(additions)


def evidence_only(evidence: list[Evidence]) -> str:
    lines = [
        "I could not verify a grounded prose answer. Available evidence:",
    ]
    for item in evidence:
        summary = (
            item.data.model_dump_json() if hasattr(item.data, "model_dump_json") else str(item.data)
        )
        lines.append(f"[{item.id}] {item.tool}: {summary}")
    return "\n".join(lines)
