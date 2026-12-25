
from datetime import datetime

from iris.tools.datetime_tool import DateTimeTool


def test_initialization():

    tool = DateTimeTool()

    assert tool is not None


def test_current_datetime():

    tool = DateTimeTool()

    result = tool.get_current_datetime()

    assert "date" in result
    assert "time" in result
    assert "day" in result
    assert "timezone" in result
    assert "datetime" in result


def test_current_date():

    tool = DateTimeTool()

    result = tool.get_current_date()

    assert result == datetime.now().astimezone().strftime("%Y-%m-%d")


def test_current_time():

    tool = DateTimeTool()

    result = tool.get_current_time()

    assert len(result) == 8


def test_current_day():

    tool = DateTimeTool()

    result = tool.get_current_day()

    assert result in [
        "Monday", "Tuesday", "Wednesday",
        "Thursday", "Friday", "Saturday", "Sunday"
    ]


def test_formatted_datetime():

    tool = DateTimeTool()

    result = tool.get_formatted_datetime()

    assert isinstance(result, str)
    assert len(result) > 10
