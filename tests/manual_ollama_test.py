from iris.models.ollama_provider import OllamaProvider


provider = OllamaProvider()

print("Checking Ollama...")

if provider.is_available():

    print("Ollama connected!")

    print("\nInstalled models:")

    for model in provider.list_models():
        print(model)

    print("\nSending prompt to Qwen...")

    response = provider.generate_response(
        "Hello! Introduce yourself as IRIS."
    )

    print("\nIRIS:", response)

else:

    print("Ollama is not available.")