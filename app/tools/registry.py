from dataclasses import dataclass


@dataclass(frozen=True)
class ToolSpec:
    name: str
    description: str
    dependencies: tuple[str, ...]
    root_gated_fields: tuple[str, ...]
    sources: tuple[str, ...]


TOOLS = {
    "cpu_info": ToolSpec(
        "cpu_info",
        "Get CPU model, core and thread counts, and clock speeds.",
        ("lscpu",),
        (),
        ("lscpu", "/proc/cpuinfo"),
    ),
    "memory_info": ToolSpec(
        "memory_info",
        "Get installed and used RAM plus optional memory slot details.",
        ("free",),
        ("slots", "slots_total", "max_capacity"),
        ("free -b", "/proc/meminfo", "dmidecode -t memory"),
    ),
    "storage_info": ToolSpec(
        "storage_info",
        "Get disks, sizes, types, transports, models, and mountpoints.",
        ("lsblk",),
        (),
        ("lsblk", "/proc/partitions", "/sys/block"),
    ),
    "gpu_info": ToolSpec(
        "gpu_info",
        "Get PCI GPUs and identify common vendors and devices.",
        ("lspci",),
        (),
        ("lspci -nn", "nvidia-smi"),
    ),
    "system_info": ToolSpec(
        "system_info",
        "Get OS, kernel, uptime, WSL, and container information.",
        (),
        (),
        ("file:/etc/os-release", "uname", "/proc/uptime", "/proc/version"),
    ),
    "battery_info": ToolSpec(
        "battery_info",
        "Get battery capacity, status, energy, and cycle count.",
        (),
        (),
        ("directory:/sys/class/power_supply",),
    ),
}
