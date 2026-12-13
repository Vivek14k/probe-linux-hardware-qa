from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

TOOL_TIMEOUT_S = 10
MINIMAL_PATH = "/usr/bin:/bin"
ALLOWED_FILE_ROOTS = (
    "/proc/",
    "/sys/class/power_supply/",
    "/sys/block/",
    "/etc/os-release",
    "/proc/uptime",
    "/proc/version",
)


class Executor:
    def run(self, argv: tuple[str, ...]) -> tuple[bool, str, str]:
        env = {"PATH": MINIMAL_PATH, "LC_ALL": "C"}
        try:
            result = subprocess.run(
                argv,
                shell=False,
                capture_output=True,
                text=True,
                timeout=TOOL_TIMEOUT_S,
                env=env,
            )
            return result.returncode == 0, result.stdout, result.stderr
        except FileNotFoundError:
            return False, "", "dependency unavailable"
        except subprocess.TimeoutExpired:
            return False, "", "command timed out"

    def read_file(self, path: str) -> tuple[bool, str, str]:
        if not is_allowlisted_file(path):
            return False, "", "file outside allowlist"
        try:
            text = Path(path).read_text(encoding="utf-8", errors="replace")
            lines = text.splitlines()
            if len(lines) > 10_000:
                text = "\n".join(lines[:10_000])
                return True, text, "output capped at 10000 lines"
            return True, text, ""
        except (FileNotFoundError, PermissionError, IsADirectoryError):
            return False, "", "file unavailable"


def is_allowlisted_file(path: str) -> bool:
    if path in {"/etc/os-release", "/proc/uptime", "/proc/version"}:
        return True
    if path.startswith("/sys/class/power_supply/"):
        relative = path[len("/sys/class/power_supply/") :]
        parts = relative.split("/")
        if len(parts) == 2:
            battery_name, filename = parts
            allowed_files = {
                "capacity",
                "status",
                "energy_full",
                "energy_full_design",
                "cycle_count",
            }
            return battery_name.startswith("BAT") and filename in allowed_files
        return "/" not in relative and relative.startswith("BAT")
    if path.startswith("/sys/block/"):
        relative = path[len("/sys/block/") :]
        return "/" not in relative
    if path.startswith("/proc/"):
        return path in {"/proc/meminfo", "/proc/cpuinfo", "/proc/partitions"}
    return False


def capability_report() -> dict[str, str]:
    report: dict[str, str] = {}
    for name, spec in __import__("app.tools.registry", fromlist=["TOOLS"]).TOOLS.items():
        missing = [dep for dep in spec.dependencies if shutil.which(dep) is None]
        report[name] = "available" if not missing else f"missing: {', '.join(missing)}"
    return report
