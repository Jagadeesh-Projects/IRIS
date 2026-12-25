
from iris.models.llm_service import LLMService


def main():

    iris = LLMService()

    print("\n========== IRIS AI ==========")
    print("Type 'exit' to stop.\n")

    while True:

        user_input = input("You: ").strip()

        if user_input.lower() == "exit":

            print("IRIS: Goodbye!")
            break

        if not user_input:
            continue

        try:

            response = iris.chat(user_input)

            print(f"\nIRIS: {response}\n")

        except Exception as error:

            print(f"\nIRIS Error: {error}\n")


if __name__ == "__main__":
    main()
