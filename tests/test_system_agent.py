
import pytest

from iris.agents.system_agent import SystemAgent


def test_initialization():

    agent = SystemAgent()

    assert agent.name == "System Agent"


def test_cpu_usage():

    agent = SystemAgent()

    usage = agent.get_cpu_usage()

    assert isinstance(usage, float)
    assert 0 <= usage <= 100


def test_memory_usage():

    agent = SystemAgent()

    memory = agent.get_memory_usage()

    assert memory["total_gb"] > 0
    assert 0 <= memory["percent"] <= 100


def test_disk_usage():

    agent = SystemAgent()

    disk = agent.get_disk_usage()

    assert disk["total_gb"] > 0
    assert 0 <= disk["percent"] <= 100


def test_system_info():

    agent = SystemAgent()

    info = agent.get_system_info()

    assert "system" in info
    assert "release" in info
    assert "processor" in info


def test_uptime():

    agent = SystemAgent()

    uptime = agent.get_uptime()

    assert uptime > 0


def test_execute_cpu():

    agent = SystemAgent()

    response = agent.execute("Check CPU usage")

    assert "CPU usage" in response


def test_execute_ram():

    agent = SystemAgent()

    response = agent.execute("Check RAM usage")

    assert "RAM Usage" in response


def test_execute_disk():

    agent = SystemAgent()

    response = agent.execute("Check disk usage")

    assert "Disk Usage" in response


def test_execute_system_info():

    agent = SystemAgent()

    response = agent.execute("Show system information")

    assert "Operating System" in response


def test_execute_uptime():

    agent = SystemAgent()

    response = agent.execute("Check uptime")

    assert "System uptime" in response


def test_empty_input():

    agent = SystemAgent()

    with pytest.raises(ValueError):
        agent.execute("")


def test_unsupported_request():

    agent = SystemAgent()

    response = agent.execute("Hello IRIS")

    assert "CPU usage" in response
