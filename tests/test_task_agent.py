
import pytest

from iris.agents.task_agent import TaskAgent


def test_initialization():

    agent = TaskAgent()

    assert agent.name == "Task Agent"
    assert agent.get_tasks() == []


def test_add_task():

    agent = TaskAgent()

    task = agent.add_task("Complete IRIS project")

    assert task["id"] == 1
    assert task["title"] == "Complete IRIS project"
    assert task["status"] == "pending"


def test_add_empty_task():

    agent = TaskAgent()

    with pytest.raises(ValueError):
        agent.add_task("")


def test_get_tasks():

    agent = TaskAgent()

    agent.add_task("Learn Python")
    agent.add_task("Build IRIS")

    assert len(agent.get_tasks()) == 2


def test_complete_task():

    agent = TaskAgent()

    agent.add_task("Complete assignment")

    assert agent.complete_task(1) is True
    assert agent.get_tasks()[0]["status"] == "completed"


def test_complete_unknown_task():

    agent = TaskAgent()

    assert agent.complete_task(99) is False


def test_delete_task():

    agent = TaskAgent()

    agent.add_task("Temporary task")

    assert agent.delete_task(1) is True
    assert agent.get_tasks() == []


def test_delete_unknown_task():

    agent = TaskAgent()

    assert agent.delete_task(99) is False


def test_execute_add_task():

    agent = TaskAgent()

    response = agent.execute("Add task: Complete IRIS")

    assert "created" in response.lower()
    assert len(agent.get_tasks()) == 1


def test_execute_list_tasks():

    agent = TaskAgent()

    agent.add_task("Learn Python")

    response = agent.execute("Show tasks")

    assert "Learn Python" in response


def test_execute_complete_task():

    agent = TaskAgent()

    agent.add_task("Complete project")

    response = agent.execute("Complete task 1")

    assert "completed" in response.lower()


def test_execute_delete_task():

    agent = TaskAgent()

    agent.add_task("Delete this task")

    response = agent.execute("Delete task 1")

    assert "deleted" in response.lower()
    assert agent.get_tasks() == []


def test_empty_input():

    agent = TaskAgent()

    with pytest.raises(ValueError):
        agent.execute("")


def test_invalid_task_id():

    agent = TaskAgent()

    response = agent.execute("Complete task abc")

    assert "valid task ID" in response


def test_unsupported_command():

    agent = TaskAgent()

    response = agent.execute("Hello IRIS")

    assert "manage tasks" in response
