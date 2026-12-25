
import pytest

from iris.tools.tool_registry import ToolRegistry
from iris.tools.permission_manager import (
    PermissionManager,
    PermissionManagerError
)


@pytest.fixture
def setup_manager():

    registry = ToolRegistry()

    registry.register(
        "calculator",
        "Performs calculations",
        lambda: 10
    )

    registry.register(
        "delete_file",
        "Deletes files",
        lambda: "Deleted",
        requires_confirmation=True
    )

    manager = PermissionManager(registry)

    return manager, registry


def test_initialization(setup_manager):

    manager, _ = setup_manager

    assert manager is not None


def test_tool_is_allowed(setup_manager):

    manager, _ = setup_manager

    assert manager.is_allowed("calculator")


def test_unknown_tool_not_allowed(setup_manager):

    manager, _ = setup_manager

    assert not manager.is_allowed("unknown")


def test_default_confirmation(setup_manager):

    manager, _ = setup_manager

    assert not manager.requires_confirmation("calculator")
    assert manager.requires_confirmation("delete_file")


def test_set_permission(setup_manager):

    manager, _ = setup_manager

    manager.set_permission("calculator", True)

    assert manager.requires_confirmation("calculator")


def test_override_permission(setup_manager):

    manager, _ = setup_manager

    manager.set_permission("delete_file", False)

    assert not manager.requires_confirmation("delete_file")


def test_unknown_tool_permission(setup_manager):

    manager, _ = setup_manager

    with pytest.raises(PermissionManagerError):
        manager.set_permission("unknown", True)


def test_invalid_permission_value(setup_manager):

    manager, _ = setup_manager

    with pytest.raises(ValueError):
        manager.set_permission("calculator", "yes")


def test_get_permission(setup_manager):

    manager, _ = setup_manager

    permission = manager.get_permission("delete_file")

    assert permission["tool_name"] == "delete_file"
    assert permission["allowed"] is True
    assert permission["requires_confirmation"] is True


def test_reset_permission(setup_manager):

    manager, _ = setup_manager

    manager.set_permission("calculator", True)
    manager.reset_permission("calculator")

    assert not manager.requires_confirmation("calculator")


def test_reset_all(setup_manager):

    manager, _ = setup_manager

    manager.set_permission("calculator", True)
    manager.set_permission("delete_file", False)

    manager.reset_all()

    assert not manager.requires_confirmation("calculator")
    assert manager.requires_confirmation("delete_file")
