from app.models import Evidence


KEYWORD_TOOLS = (
    ("cpu", "cpu_info"),
    ("processor", "cpu_info"),
    ("ram", "memory_info"),
    ("memory", "memory_info"),
    ("upgrade", "memory_info"),
    ("slot", "memory_info"),
    ("ssd", "storage_info"),
    ("disk", "storage_info"),
    ("storage", "storage_info"),
    ("drive", "storage_info"),
    ("nvme", "storage_info"),
    ("gpu", "gpu_info"),
    ("graphics", "gpu_info"),
    ("battery", "battery_info"),
    ("os", "system_info"),
    ("linux", "system_info"),
    ("kernel", "system_info"),
    ("wsl", "system_info"),
)


def plan_tools(question: str) -> list[str]:
    lowered = question.lower()
    return [tool for keyword, tool in KEYWORD_TOOLS if keyword in lowered]


def answer_from_evidence(question: str, evidence: list[Evidence]) -> str:
    parts: list[str] = []
    for item in evidence:
        if item.tool == "cpu_info" and item.data:
            data = item.data
            if isinstance(data, dict):
                data = data
            claims = []
            if getattr(data, "model_name", None):
                claims.append(f"{data.model_name}")
            if getattr(data, "cores", None):
                claims.append(f"{data.cores} physical cores")
            if getattr(data, "threads", None):
                claims.append(f"{data.threads} threads")
            if getattr(data, "max_mhz", None):
                claims.append(f"max {data.max_mhz} MHz")
            if claims:
                parts.append("The CPU is " + ", ".join(claims) + f" [{item.id}].")
        elif item.tool == "memory_info" and item.data:
            data = item.data
            claims = []
            if getattr(data, "installed_bytes", None) is not None:
                claims.append(f"{_gib(data.installed_bytes)} GiB installed")
            if getattr(data, "used_bytes", None) is not None:
                claims.append(f"{_gib(data.used_bytes)} GiB used")
            if getattr(data, "available_bytes", None) is not None:
                claims.append(f"{_gib(data.available_bytes)} GiB available")
            if data.slots_requires_root:
                claims.append(
                    "slot and maximum-capacity details need root; run "
                    '`sudo -E probe ask "How much RAM do I have, and can I upgrade?"`'
                )
            elif getattr(data, "slots_total", None) is not None:
                used_slots = sum(slot.size_bytes is not None for slot in data.slots)
                claims.append(f"{used_slots} of {data.slots_total} memory slots are populated")
            if getattr(data, "max_capacity_bytes", None) is not None:
                claims.append(f"the board supports up to {_gib(data.max_capacity_bytes)} GiB")
            if claims:
                parts.append("Memory: " + "; ".join(claims) + f" [{item.id}].")
        elif item.tool == "storage_info" and item.data:
            values = []
            for disk in item.data:
                kind = str(disk.kind).upper()
                size = _gib(disk.size_bytes) if disk.size_bytes is not None else None
                description = f"{disk.name}: {kind}"
                if size is not None:
                    description += f", {_gib(disk.size_bytes)} GiB"
                if disk.transport:
                    description += f", transport {disk.transport}"
                if disk.model:
                    description += f", model {disk.model}"
                values.append(description)
            if values:
                parts.append("Storage: " + "; ".join(values) + f" [{item.id}].")
            else:
                parts.append(f"No storage devices were identified [{item.id}].")
        elif item.tool == "gpu_info" and item.data:
            values = []
            for gpu in item.data:
                name = gpu.model or gpu.pci_id or "Unknown GPU"
                values.append(f"{gpu.vendor}: {name}")
            if values:
                parts.append("GPU: " + "; ".join(values) + f" [{item.id}].")
            else:
                parts.append(f"No GPU was identified [{item.id}].")
        elif item.tool == "battery_info" and item.data:
            data = item.data
            if not data.present:
                parts.append(f"No battery was found [{item.id}].")
            else:
                claims = []
                if data.capacity_percent is not None:
                    claims.append(f"{data.capacity_percent}%")
                if data.status:
                    claims.append(f"status {data.status}")
                if claims:
                    parts.append("Battery: " + ", ".join(claims) + f" [{item.id}].")
        elif item.tool == "system_info" and item.data:
            data = item.data
            claims = []
            if data.name:
                claims.append(data.name)
            if data.version:
                claims.append(data.version)
            if data.kernel:
                claims.append(f"kernel {data.kernel}")
            if data.wsl:
                claims.append("running under WSL")
            if data.container:
                claims.append("running in a container")
            if claims:
                parts.append("System: " + ", ".join(claims) + f" [{item.id}].")
    if not parts:
        return "I could not determine this from the available evidence. The needed tool returned no usable data."
    return " ".join(parts)


def _gib(value: int) -> str:
    gib = value / (1024**3)
    if gib.is_integer():
        return str(int(gib))
    return f"{gib:.1f}"
