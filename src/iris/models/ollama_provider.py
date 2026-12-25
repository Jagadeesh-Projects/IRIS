
import logging

from ollama import Client

from iris.infrastructure.settings import settings


logger = logging.getLogger(__name__)


class OllamaProviderError(Exception):
    """Base exception for Ollama provider errors."""


class OllamaConnectionError(OllamaProviderError):
    """Raised when Ollama cannot be reached."""


class ModelNotFoundError(OllamaProviderError):
    """Raised when the requested model is unavailable."""


class OllamaProvider:

    def __init__(self):

        self.host = settings.OLLAMA_BASE_URL
        self.model = settings.OLLAMA_MODEL

        self.client = Client(host=self.host)

        logger.info(
            "Ollama provider initialized: %s",
            self.host
        )

    def is_available(self) -> bool:

        try:
            self.client.list()
            return True

        except Exception as error:

            logger.warning(
                "Ollama server unavailable: %s",
                error
            )

            return False

    def list_models(self) -> list[str]:

        try:
            response = self.client.list()

            return [
                model.model
                for model in response.models
            ]

        except Exception as error:

            raise OllamaConnectionError(
                f"Unable to retrieve models: {error}"
            ) from error

    def model_exists(self, model_name: str) -> bool:

        return model_name in self.list_models()

    def generate_response(
        self,
        prompt: str,
        model_name: str | None = None,
        temperature: float = 0.7
    ) -> str:

        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        selected_model = model_name or self.model

        if not self.model_exists(selected_model):

            raise ModelNotFoundError(
                f"Model '{selected_model}' is not installed."
            )

        return self.generate_chat(
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            model_name=selected_model,
            temperature=temperature
        )

    def generate_chat(
        self,
        messages: list[dict],
        model_name: str | None = None,
        temperature: float = 0.7
    ) -> str:

        if not messages:
            raise ValueError("Messages cannot be empty.")

        selected_model = model_name or self.model

        if not self.model_exists(selected_model):

            raise ModelNotFoundError(
                f"Model '{selected_model}' is not installed."
            )

        try:

            response = self.client.chat(
                model=selected_model,
                messages=messages,
                options={
                    "temperature": temperature
                }
            )

            content = response.message.content

            logger.info(
                "Response generated using %s",
                selected_model
            )

            return content.strip()

        except OllamaProviderError:
            raise

        except Exception as error:

            logger.exception(
                "LLM response generation failed"
            )

            raise OllamaProviderError(
                f"Failed to generate response: {error}"
            ) from error
