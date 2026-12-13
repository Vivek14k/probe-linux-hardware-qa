from app.models import BatteryInfo, CpuInfo, MemoryInfo, OsInfo, StorageDevice


def test_missing_fields_are_none() -> None:
    assert CpuInfo().model_name is None


def test_memory_slots_default_empty() -> None:
    assert MemoryInfo().slots == []


def test_battery_default_not_present() -> None:
    assert BatteryInfo().present is False


def test_storage_mountpoints_default_empty() -> None:
    assert StorageDevice(name="sda", kind="ssd").mountpoints == []


def test_os_container_defaults_false() -> None:
    assert OsInfo().container is False
