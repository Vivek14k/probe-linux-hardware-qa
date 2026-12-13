from app.llm.scripted import plan_tools


def test_ram_planner_selects_memory() -> None:
    assert "memory_info" in plan_tools("How much RAM do I have?")


def test_nvme_planner_selects_storage() -> None:
    assert "storage_info" in plan_tools("Is my SSD NVMe?")


def test_gpu_planner_selects_gpu() -> None:
    assert "gpu_info" in plan_tools("What GPU do I have?")


def test_battery_planner_selects_battery() -> None:
    assert "battery_info" in plan_tools("What is my battery capacity?")


def test_unknown_question_falls_back_system() -> None:
    assert plan_tools("What is the color of my CPU?") == ["cpu_info"]
