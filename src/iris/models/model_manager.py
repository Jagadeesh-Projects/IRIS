
import logging

from iris.infrastructure.settings import settings

from iris.models.ollama_provider import (
    OllamaProvider,
    OllamaProviderError,
    ModelNotFoundError
)


logger = logging.getLogger(__name__)


class ModelManagerError(Exception):
    """Base exception for model manager errors."""


class ModelUnavailableError(ModelManagerError):
    """Raised when the requested model is unavailable."""


class ModelManager:

    def __init__(self, provider=None):

        self.provider = provider or OllamaProvider()

        self.active_model = settings.OLLAMA_MODEL

        logger.info(
            "Model Manager initialized: %s",
            self.active_model
        )

    def get_available_models(self) -> list[str]:

        try:
            return self.provider.list_models()

        except OllamaProviderError as error:

            raise ModelManagerError(
                f"Unable to retrieve models: {error}"
            ) from error

    def get_active_model(self) -> str:

        return self.active_model

    def switch_model(self, model_name: str) -> bool:

        if not model_name or not model_name.strip():
            raise ValueError("Model name cannot be empty.")

        try:

            if not self.provider.model_exists(model_name):

                raise ModelUnavailableError(
                    f"Model '{model_name}' is not installed."
                )

            self.active_model = model_name

            logger.info(
                "Active model switched to: %s",
                model_name
            )

            return True

        except OllamaProviderError as error:

            raise ModelManagerError(
                f"Model switching failed: {error}"
            ) from error

    def is_model_available(self) -> bool:

        try:
            return self.provider.model_exists(
                self.active_model
            )

        except OllamaProviderError as error:

            raise ModelManagerError(
                f"Unable to verify model: {error}"
            ) from error

    def generate_response(self, prompt: str) -> str:

        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        try:

            return self.provider.generate_response(
                prompt=prompt,
                model_name=self.active_model
            )

        except ModelNotFoundError as error:

            raise ModelUnavailableError(
                str(error)
            ) from error

        except OllamaProviderError as error:

            raise ModelManagerError(
                f"Response generation failed: {error}"
            ) from error

    def generate_chat(self, messages: list[dict]) -> str:

        if not messages:
            raise ValueError("Messages cannot be empty.")

        try:

            return self.provider.generate_chat(
                messages=messages,
                model_name=self.active_model
            )

        except ModelNotFoundError as error:

            raise ModelUnavailableError(
                str(error)
            ) from error

        except OllamaProviderError as error:

            raise ModelManagerError(
                f"Chat generation failed: {error}"
            ) from error
