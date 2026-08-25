import json
import os

from app.agent import SupportAgent


def load_cases():
    with open(
        "evaluation/visible-cases.json",
        "r",
        encoding="utf-8",
    ) as f:
        return json.load(f)["cases"]


def main():
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY is not set."
        )

    agent = SupportAgent(api_key=api_key)

    cases = load_cases()

    for case in cases:
        print("=" * 80)
        print(f"CASE: {case['id']}")
        print(f"CATEGORY: {case['category']}")

        for message in case["messages"]:
            print(f"\nUSER: {message['content']}")

            answer = agent.handle(message["content"])

            print(f"AGENT: {answer}")

        print()


if __name__ == "__main__":
    main()