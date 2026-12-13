# Demo Transcript

```text
> uv run probe ask "How much RAM do I have?" --offline --provider scripted
Memory: 16 GiB installed [E1].

Evidence Trace
Tool         Source           Duration  Status
memory_info  argv: free -b    3 ms      ok

> uv run probe ask "Is my SSD NVMe?" --offline --provider scripted
Storage: nvme0n1: NVME, 512 GiB, transport nvme [E1].

> uv run probe ask "What GPU do I have?" --offline --provider scripted
GPU: Intel: 01:00.0 VGA compatible controller [E1].
```

The transcript is generated from fixture-backed offline behavior and contains no model output
or host-dependent serial information.
