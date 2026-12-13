from __future__ import annotations

import json
import shutil

import typer
from rich.console import Console

from app.agent.loop import AgentLoop
from app.agent.session import EvidenceSession
from app.llm.client import OpenAiCompatibleClient
from app.settings import Settings
from app.tools.collector import ToolRegistry
from app.tools.registry import TOOLS
from app.ui.render import (
    render_answer,
    render_evidence_json,
    render_tools,
    render_trace,
)

app = typer.Typer(add_completion=False)
console = Console(force_terminal=None)


@app.command()
def ask(
    question: str,
    json_output: bool = typer.Option(False, "--json"),
    offline: bool = typer.Option(False, "--offline"),
    provider: str = typer.Option("ollama", "--provider"),
    refresh: bool = typer.Option(False, "--refresh"),
    allow_root_tools: bool = typer.Option(False, "--allow-root-tools"),
    no_redact: bool = typer.Option(False, "--no-redact"),
) -> None:
    settings = Settings()
    if offline and provider not in {"ollama", "scripted"}:
        raise typer.BadParameter("--offline is incompatible with a remote provider")
    scripted = provider == "scripted" or offline
    client = None
    if not scripted:
        if offline:
            scripted = True
        else:
            if provider == "openai" and not settings.llm_api_key:
                raise typer.BadParameter("OpenAI provider requires PROBE_LLM_API_KEY")
            client = OpenAiCompatibleClient(
                settings.llm_base_url,
                settings.llm_api_key,
                settings.llm_model,
                settings.temperature,
            )

    loop = AgentLoop(
        ToolRegistry(allow_root_tools=allow_root_tools),
        EvidenceSession(),
        scripted=scripted,
        llm_client=client,
    )
    answer, evidence, trace = loop.run(question, refresh=refresh)
    if json_output:
        console.print_json(
            data=render_evidence_json(answer, evidence, trace),
        )
    else:
        render_answer(console, answer)
        render_trace(console, trace)


@app.command()
def chat(
    offline: bool = typer.Option(False, "--offline"),
    provider: str = typer.Option("ollama", "--provider"),
    refresh: bool = typer.Option(False, "--refresh"),
    allow_root_tools: bool = typer.Option(False, "--allow-root-tools"),
    no_redact: bool = typer.Option(False, "--no-redact"),
) -> None:
    settings = Settings()
    scripted = provider == "scripted" or offline
    client = None
    if not scripted:
        client = OpenAiCompatibleClient(
            settings.llm_base_url,
            settings.llm_api_key,
            settings.llm_model,
            settings.temperature,
        )
    session = EvidenceSession()
    loop = AgentLoop(
        ToolRegistry(allow_root_tools=allow_root_tools),
        session,
        scripted=scripted,
        llm_client=client,
    )
    console.print("[bold]Probe[/bold] local hardware assistant. Ctrl-D or 'exit' to quit.")
    while True:
        try:
            question = console.input("[bold cyan]>[/bold cyan] ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if question.lower() in {"exit", "quit"}:
            break
        if not question:
            continue
        force_refresh = refresh or "refresh" in question.lower()
        answer, evidence, trace = loop.run(question, refresh=force_refresh)
        render_trace(console, trace)
        render_answer(console, answer)


@app.command()
def tools(
    json_output: bool = typer.Option(False, "--json"),
) -> None:
    report: dict[str, str] = {}
    for name, spec in TOOLS.items():
        missing = [
            dependency for dependency in spec.dependencies if shutil.which(dependency) is None
        ]
        report[name] = "available" if not missing else f"missing: {', '.join(missing)}"
    if json_output:
        print(json.dumps(report, sort_keys=True))
    else:
        render_tools(console, report)


if __name__ == "__main__":
    app()
