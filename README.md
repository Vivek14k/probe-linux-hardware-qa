# Probe

Probe is a local, evidence-grounded Linux hardware Q&A assistant. It inspects only the
machine on which it runs, with fixed read-only commands and allow-listed file reads.

## Flow

1. The user asks a hardware question.
2. The explicit agent loop selects one of six read-only tools and validates its arguments.
3. Parsers normalize command output, evidence records retain the source, and the answer cites
   evidence IDs.

```mermaid
flowchart LR
    Q[Question] --> A[Agent loop]
    A --> T[Tool registry]
    T --> E[Structured evidence]
    E --> P[Parsers]
    P --> G[Grounding check]
    G --> R[Answer with citations]
```

## Quickstart

```bash
uv sync
ollama pull qwen3:8b
uv run probe chat
```

One-shot and offline examples:

```bash
uv run probe ask "How much RAM do I have?"
uv run probe ask "How much RAM do I have?" --json
uv run probe ask "Is my SSD NVMe?" --offline --provider scripted
```

## Tools

| Tool | Primary source | Fallback |
|---|---|---|
| `cpu_info` | `lscpu -J` | `lscpu`, `/proc/cpuinfo` |
| `memory_info` | `free -b` | `/proc/meminfo`; DMI slots require root |
| `storage_info` | `lsblk -J` | `/proc/partitions`, `/sys/block` |
| `gpu_info` | `lspci -nn` | raw PCI IDs |
| `system_info` | `/etc/os-release` | `uname`, `/proc/uptime`, `/proc/version` |
| `battery_info` | `/sys/class/power_supply/BAT*` | clean no-battery result |

## Safety

- Fixed `argv` subprocess calls use `shell=False`; no shell strings are constructed.
- `/proc`, `/sys`, and `/etc/os-release` reads are allow-listed and capped.
- Tool arguments are Pydantic-validated and may not contain extra fields.
- No command runs with elevation unless `--allow-root-tools` is explicitly set.
- Tool output is parsed before it reaches a model, and citation grounding is enforced.

Serial values are redacted from structured evidence by default. `--no-redact` is an explicit
opt-out for output shared only with trusted parties.

## Root-gated fields

| Field | Reason | Remedy |
|---|---|---|
| Memory slots and maximum board capacity | DMI table access | `sudo -E probe ask "How much RAM do I have, and can I upgrade?"` |

Probe never prompts for a password or invokes `pkexec`.

## Privacy

The default provider is local Ollama. A remote provider receives the question and compact
structured summaries, never raw command output. `--offline` refuses remote use. There is no
telemetry, update checking, or telemetry endpoint.

## Limitations

Probe identifies container and WSL environments and does not present container-visible
hardware as host hardware. Missing binaries degrade fields. Phrasing depends on the selected
model, but facts remain evidence-grounded. Probe targets Linux only.

## Production next steps

- Add provider/model upgrade support behind the existing provider seam.
- Add fixture-backed distro CI across Ubuntu, Fedora, and ARM.
- Expose tools through an MCP-compatible boundary after the core safety model is reused.
