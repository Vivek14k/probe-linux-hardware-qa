from app.tools.registry import TOOLS


def test_registry_has_six_tools() -> None:
    assert set(TOOLS) == {
        "cpu_info",
        "memory_info",
        "storage_info",
        "gpu_info",
        "system_info",
        "battery_info",
    }


def test_memory_tool_declares_root_fields() -> None:
    assert "slots" in TOOLS["memory_info"].root_gated_fields


def test_registry_dependencies_are_strings() -> None:
    assert all(
        isinstance(dependency, str) for spec in TOOLS.values() for dependency in spec.dependencies
    )


def test_each_tool_has_primary_source() -> None:
    assert all(spec.sources for spec in TOOLS.values())
