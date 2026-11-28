from harness.loader import load_harness_config
from harness.runtime import run_agent


def main():
    try:
        config = load_harness_config()

        print("=" * 60)
        print("Enterprise Sales Intelligence Agent")
        print("=" * 60)
        print(f"Agent: {config['agent']['name']}")
        print(f"Model: {config['agent']['model']}")
        print("Type 'exit' to quit.")
        print()

        while True:
            user_input = input("You: ").strip()

            if user_input.lower() in {"exit", "quit"}:
                print("Agent: Goodbye!")
                break

            if not user_input:
                continue

            try:
                response = run_agent(
                    user_input=user_input,
                    config=config
                )
                print(f"\nAgent: {response}\n")

            except Exception as exc:
                print(f"\nApplication error: {exc}\n")

    except Exception as exc:
        print(f"Startup error: {exc}")


if __name__ == "__main__":
    main()