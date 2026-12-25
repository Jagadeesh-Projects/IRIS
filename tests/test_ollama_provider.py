
from types import SimpleNamespace

import pytest

from iris.models.ollama_provider import (
    OllamaProvider,
    ModelNotFoundError
)


@pytest.fixture
def provider():

    return OllamaProvider()


def test_ollama_availability(provider):

    provider.client.list = lambda: SimpleNamespace(
        models=[]
    )

    assert provider.is_available() is True


def test_list_models(provider):

    provider.client.list = lambda: SimpleNamespace(
        models=[
            SimpleNamespace(model="qwen3:4b-instruct")
        ]
    )

    models = provider.list_models()

    assert "qwen3:4b-instruct" in models


def test_generate_response(provider):

    provider.client.list = lambda: SimpleNamespace(
        models=[
            SimpleNamespace(model="qwen3:4b-instruct")
        ]
    )

    provider.client.chat = lambda **kwargs: SimpleNamespace(
        message=SimpleNamespace(
            content="Hello! I am IRIS."
        )
    )

    response = provider.generate_response(
        "Hello IRIS"
    )

    assert response == "Hello! I am IRIS."


def test_missing_model(provider):

    provider.client.list = lambda: SimpleNamespace(
        models=[]
    )

    with pytest.raises(ModelNotFoundError):

        provider.generate_response(
            "Hello",
            model_name="unknown-model"
        )


def test_empty_prompt(provider):

    with pytest.raises(ValueError):

        provider.generate_response("")
