from app.models import Evidence
from app.tools.battery import collect_battery
from app.tools.cpu import collect_cpu
from app.tools.executor import Executor
from app.tools.gpu import collect_gpu
from app.tools.memory import collect_memory
from app.tools.storage import collect_storage
from app.tools.system import collect_system


class ToolRegistry:
    def __init__(self, allow_root_tools: bool = False) -> None:
        self.executor = Executor()
        self.allow_root_tools = allow_root_tools

    def execute(self, name: str) -> Evidence:
        if name == "cpu_info":
            return collect_cpu(self.executor)
        if name == "memory_info":
            return collect_memory(self.executor, self.allow_root_tools)
        if name == "storage_info":
            return collect_storage(self.executor)
        if name == "gpu_info":
            return collect_gpu(self.executor)
        if name == "system_info":
            return collect_system(self.executor)
        if name == "battery_info":
            return collect_battery(self.executor)
        if name not in {
            "cpu_info",
            "memory_info",
            "storage_info",
            "gpu_info",
            "system_info",
            "battery_info",
        }:
            raise ValueError(f"Unknown tool: {name}")
        raise ValueError(f"Unknown tool: {name}")
