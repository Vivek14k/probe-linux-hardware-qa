from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class CpuInfo(StrictModel):
    model_name: str | None = None
    cores: int | None = None
    threads: int | None = None
    base_mhz: int | None = None
    max_mhz: int | None = None
    architecture: str | None = None
    flags: list[str] = Field(default_factory=list)


class MemorySlot(StrictModel):
    bank: str
    size_bytes: int | None = None
    type: str | None = None
    speed_mts: int | None = None


class MemoryInfo(StrictModel):
    installed_bytes: int | None = None
    used_bytes: int | None = None
    available_bytes: int | None = None
    slots: list[MemorySlot] = Field(default_factory=list)
    slots_total: int | None = None
    max_capacity_bytes: int | None = None
    slots_requires_root: bool = False


class StorageDevice(StrictModel):
    name: str
    size_bytes: int | None = None
    kind: str
    transport: str | None = None
    model: str | None = None
    mountpoints: list[str] = Field(default_factory=list)


class GpuInfo(StrictModel):
    vendor: str
    model: str | None = None
    pci_id: str | None = None
    dedicated_bytes: int | None = None


class OsInfo(StrictModel):
    name: str | None = None
    version: str | None = None
    kernel: str | None = None
    uptime_seconds: int | None = None
    container: bool = False
    wsl: bool = False


class BatteryInfo(StrictModel):
    present: bool = False
    capacity_percent: int | None = None
    status: str | None = None
    energy_full_wh: float | None = None
    energy_full_design_wh: float | None = None
    cycle_count: int | None = None


class Evidence(StrictModel):
    id: str
    tool: str
    source: str
    started_at: datetime
    duration_ms: int
    ok: bool
    requires_root: bool = False
    data: Any
    warnings: list[str] = Field(default_factory=list)
    redacted_fields: list[str] = Field(default_factory=list)


class TraceItem(StrictModel):
    tool: str
    source: str
    duration_ms: int
    status: str
    cached: bool = False
