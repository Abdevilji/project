from .agent import Agent


def main() -> None:
    agent = Agent()
    print("Agent Interface CLI started. Type 'exit' or 'quit' to stop.")

    while True:
        user_input = input("You: ").strip()
        if not user_input:
            continue
        if user_input.lower() in ("exit", "quit", "bye"):
            print("Goodbye.")
            break

        response = agent.next(user_input)
        print(f"Agent: {response['message']}")


if __name__ == "__main__":
    main()
