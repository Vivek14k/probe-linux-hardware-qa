from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from app.models import Evidence, TraceItem


def render_answer(console: Console, answer: str) -> None:
    console.print(Panel(answer, title="Answer", border_style="cyan"))


def render_trace(console: Console, trace: list[TraceItem]) -> None:
    if not trace:
        return
    table = Table(title="Evidence Trace")
    table.add_column("Tool")
    table.add_column("Source")
    table.add_column("Duration")
    table.add_column("Status")
    for item in trace:
        table.add_row(
            item.tool,
            item.source,
            f"{item.duration_ms} ms",
            "cached" if item.cached else item.status,
        )
    console.print(table)


def render_tools(console: Console, report: dict[str, str]) -> None:
    table = Table(title="Hardware Tools")
    table.add_column("Tool")
    table.add_column("Status")
    for name, status in report.items():
        table.add_row(name, status)
    console.print(table)


def render_evidence_json(
    answer: str, evidence: list[Evidence], trace: list[TraceItem]
) -> dict[str, object]:
    return {
        "answer": answer,
        "evidence": [item.model_dump(mode="json") for item in evidence],
        "trace": [item.model_dump(mode="json") for item in trace],
    }
