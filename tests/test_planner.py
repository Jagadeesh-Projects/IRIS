
import pytest

from iris.core.planner import Planner


def test_initialization():
    planner = Planner()

    assert planner.get_plan() == []


def test_create_plan():
    planner = Planner()

    plan = planner.create_plan("Research Python")

    assert len(plan) == 1
    assert plan[0]["description"] == "Research Python"
    assert plan[0]["status"] == "pending"


def test_empty_input():
    planner = Planner()

    with pytest.raises(ValueError):
        planner.create_plan("")


def test_add_step():
    planner = Planner()

    planner.create_plan("Build IRIS")
    planner.add_step("Create the memory agent")

    plan = planner.get_plan()

    assert len(plan) == 2
    assert plan[1]["step"] == 2


def test_update_step_status():
    planner = Planner()

    planner.create_plan("Build IRIS")
    planner.update_step_status(1, "completed")

    assert planner.get_plan()[0]["status"] == "completed"


def test_invalid_status():
    planner = Planner()

    planner.create_plan("Build IRIS")

    with pytest.raises(ValueError):
        planner.update_step_status(1, "unknown")


def test_unknown_step():
    planner = Planner()

    with pytest.raises(ValueError):
        planner.update_step_status(1, "completed")


def test_get_plan_returns_copy():
    planner = Planner()

    planner.create_plan("Build IRIS")

    plan = planner.get_plan()
    plan[0]["status"] = "completed"

    assert planner.get_plan()[0]["status"] == "pending"


def test_clear_plan():
    planner = Planner()

    planner.create_plan("Build IRIS")
    planner.clear_plan()

    assert planner.get_plan() == []
