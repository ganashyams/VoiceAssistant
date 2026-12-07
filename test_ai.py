from ai_brain import AIBrain


def main():
    brain = AIBrain()
    print("\nAstra AI test is ready.")
    print("Type 'exit' to stop.\n")

    while True:
        question = input("You: ").strip()
        if question.lower() in {"exit", "quit"}:
            print("Test ended.")
            break
        if question:
            print("\nAstra:", brain.get_response(question), "\n")


if __name__ == "__main__":
    main()
