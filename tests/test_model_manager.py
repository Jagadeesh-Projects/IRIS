
from types import SimpleNamespace

import pytest

from iris.models.model_manager import (
    ModelManager,
    ModelUnavailableError
)


class MockProvider:

    def __init__(self):

        self.models = [
            "qwen3:4b-instruct",
            "llama3.2:3b"
        ]

    def list_models(self):

        return self.models

    def model_exists(self, model_name):

        return model_name in self.models

    def generate_response(
        self,
        prompt,
        model_name=None
    ):

        return f"Response from {model_name}"


@pytest.fixture
def manager():

    provider = MockProvider()

    return ModelManager(provider=provider)


def test_initial_active_model(manager):

    assert manager.get_active_model() == "qwen3:4b-instruct"


def test_get_available_models(manager):

    models = manager.get_available_models()

    assert "qwen3:4b-instruct" in models


def test_switch_model(manager):

    result = manager.switch_model("llama3.2:3b")

    assert result is True

    assert manager.get_active_model() == "llama3.2:3b"


def test_switch_invalid_model(manager):

    with pytest.raises(ModelUnavailableError):

        manager.switch_model("unknown-model")


def test_model_availability(manager):

    assert manager.is_model_available() is True


def test_generate_response(manager):

    response = manager.generate_response(
        "Hello IRIS"
    )

    assert response == "Response from qwen3:4b-instruct"


def test_empty_prompt(manager):

    with pytest.raises(ValueError):

        manager.generate_response("")
