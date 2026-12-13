from __future__ import annotations

import json
from typing import Any

from app.agent.grounding import check_answer, evidence_only
from app.agent.prompts import SYSTEM_PROMPT
from app.agent.session import EvidenceSession
from app.llm.scripted import answer_from_evidence, plan_tools
from app.models import Evidence, TraceItem
from app.tools.collector import ToolRegistry

MAX_TOOL_CALLS = 6

TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": {},
                "additionalProperties": False,
            },
        },
    }
    for name, description in (
        ("cpu_info", "Get CPU model, core count, and clock speeds."),
        ("memory_info", "Get installed and used RAM plus optional slot details."),
        ("storage_info", "Get disks and SSD/NVMe/HDD information."),
        ("gpu_info", "Get GPU identities."),
        ("system_info", "Get OS, kernel, WSL, and container information."),
        ("battery_info", "Get battery status and capacity."),
    )
]


class AgentLoop:
    def __init__(
        self,
        registry: ToolRegistry,
        session: EvidenceSession,
        scripted: bool = False,
        llm_client: Any | None = None,
    ) -> None:
        self.registry = registry
        self.session = session
        self.scripted = scripted
        self.llm_client = llm_client

    def run(
        self, question: str, refresh: bool = False
    ) -> tuple[str, list[Evidence], list[TraceItem]]:
        if refresh:
            self.session.clear()
        evidence: list[Evidence] = []
        trace: list[TraceItem] = []

        if self.scripted:
            names = plan_tools(question)
            if not names:
                names = ["system_info"]
            for name in names[:MAX_TOOL_CALLS]:
                item, cached = self._collect(name)
                evidence.append(item)
                trace.append(
                    TraceItem(
                        tool=name,
                        source=item.source,
                        duration_ms=item.duration_ms,
                        status="cached"
                        if cached
                        else ("root needed" if item.requires_root else "ok"),
                        cached=cached,
                    )
                )
            answer = answer_from_evidence(question, evidence)
        else:
            answer, evidence, trace = self._run_llm(question)

        grounded, findings = check_answer(answer, evidence)
        if not grounded:
            repair_answer = f"{answer}\nGrounding findings: {'; '.join(findings)}"
            grounded, findings = check_answer(repair_answer, evidence)
            if not grounded:
                answer = evidence_only(evidence)
        return answer, evidence, trace

    def _run_llm(self, question: str) -> tuple[str, list[Evidence], list[TraceItem]]:
        evidence: list[Evidence] = []
        trace: list[TraceItem] = []
        messages: list[dict[str, Any]] = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": question},
        ]
        if self.llm_client is None:
            return (
                "I could not determine this because no model provider is available.",
                evidence,
                trace,
            )

        malformed = 0
        for _ in range(MAX_TOOL_CALLS):
            response = self.llm_client.chat(messages, TOOL_SCHEMAS)
            choice = response.get("choices", [{}])[0]
            message = choice.get("message", {})
            tool_calls = message.get("tool_calls") or []
            if tool_calls:
                messages.append(message)
                for call in tool_calls:
                    try:
                        function = call["function"]
                        name = function["name"]
                        arguments = function.get("arguments") or "{}"
                        parsed = json.loads(arguments)
                        if not isinstance(parsed, dict) or parsed:
                            raise ValueError("tool arguments must be an empty object")
                    except (KeyError, json.JSONDecodeError, ValueError):
                        malformed += 1
                        continue
                    try:
                        item, cached = self._collect(name)
                    except ValueError:
                        malformed += 1
                        continue
                    evidence.append(item)
                    trace.append(
                        TraceItem(
                            tool=name,
                            source=item.source,
                            duration_ms=item.duration_ms,
                            status="cached"
                            if cached
                            else ("root needed" if item.requires_root else "ok"),
                            cached=cached,
                        )
                    )
                    summary = (
                        item.data.model_dump(mode="json")
                        if hasattr(item.data, "model_dump")
                        else item.data
                    )
                    messages.append(
                        {
                            "role": "tool",
                            "tool_call_id": call.get("id", name),
                            "content": json.dumps(summary, default=str),
                        }
                    )
                if malformed >= 2:
                    break
                continue
            content = message.get("content")
            if isinstance(content, str) and content:
                return content, evidence, trace
            break
        if evidence:
            answer = answer_from_evidence(question, evidence)
        else:
            answer = "I could not determine this because no usable evidence was collected."
        return answer, evidence, trace

    def _collect(self, name: str) -> tuple[Evidence, bool]:
        cached = self.session.get(name)
        if cached is not None:
            return cached, True
        item = self.registry.execute(name)
        evidence_id = f"E{len(self.session.evidence()) + 1}"
        item.id = evidence_id
        self.session.put(item)
        return item, False
