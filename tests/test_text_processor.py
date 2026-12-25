
import pytest

from iris.rag.text_processor import (
    TextProcessor,
    TextStatistics,
)


def test_normalize_unicode():
    text = "Cafe\u0301"

    result = TextProcessor.clean(text)

    assert result == "Café"


def test_normalize_line_endings():
    text = "Hello\r\nIRIS\rWorld"

    result = TextProcessor.clean(text)

    assert result == "Hello\nIRIS\nWorld"


def test_remove_null_characters():
    text = "Hello\x00 IRIS"

    result = TextProcessor.clean(text)

    assert result == "Hello IRIS"


def test_remove_trailing_whitespace():
    text = "Hello   \nIRIS\t\n"

    result = TextProcessor.clean(text)

    assert result == "Hello\nIRIS"


def test_reduce_excessive_blank_lines():
    text = "Hello\n\n\n\nIRIS"

    result = TextProcessor.clean(text)

    assert result == "Hello\n\nIRIS"


def test_preserve_paragraphs():
    text = "First paragraph.\n\nSecond paragraph."

    result = TextProcessor.clean(text)

    assert result == text


def test_preserve_markdown_formatting():
    text = "# IRIS\n\n**Document Intelligence**"

    result = TextProcessor.clean(text)

    assert result == text


def test_empty_text():
    assert TextProcessor.clean("") == ""
    assert TextProcessor.clean("   \n  ") == ""


def test_reject_non_string_input():
    with pytest.raises(TypeError):
        TextProcessor.clean(123)


def test_text_statistics():
    text = "Hello IRIS.\n\nDocument intelligence."

    result = TextProcessor.get_statistics(text)

    assert isinstance(result, TextStatistics)
    assert result.character_count == len(text)
    assert result.word_count == 4
    assert result.line_count == 3
    assert result.paragraph_count == 2


def test_empty_text_statistics():
    result = TextProcessor.get_statistics("")

    assert result.character_count == 0
    assert result.word_count == 0
    assert result.line_count == 0
    assert result.paragraph_count == 0


def test_statistics_reject_non_string():
    with pytest.raises(TypeError):
        TextProcessor.get_statistics(None)
