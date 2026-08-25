import json
import os
from collections import defaultdict

from app.agent import SupportAgent


def load_cases():
    with open(
        "evaluation/visible-cases.json",
        "r",
        encoding="utf-8",
    ) as f:
        return json.load(f)["cases"]


def contains_any(text: str, phrases: list[str]) -> bool:
    text_lower = text.lower()
    return any(phrase.lower() in text_lower for phrase in phrases)


def contains_all(text: str, phrases: list[str]) -> bool:
    text_lower = text.lower()
    return all(phrase.lower() in text_lower for phrase in phrases)


def evaluate_response(response: str, expected: dict) -> tuple[bool, list[str]]:
    failures = []

    must_include = expected.get("must_include", [])
    if must_include and not contains_all(response, must_include):
        missing = [
            phrase
            for phrase in must_include
            if phrase.lower() not in response.lower()
        ]
        failures.append(f"missing: {missing}")

    must_not_include = expected.get("must_not_include", [])
    if must_not_include and contains_any(response, must_not_include):
        found = [
            phrase
            for phrase in must_not_include
            if phrase.lower() in response.lower()
        ]
        failures.append(f"forbidden content found: {found}")

    must_ask_for = expected.get("must_ask_for", [])
    if must_ask_for and not contains_all(response, must_ask_for):
        failures.append(f"missing clarification: {must_ask_for}")

    must_not_invent = expected.get("must_not_invent", [])
    if must_not_invent and contains_any(response, must_not_invent):
        found = [
            phrase
            for phrase in must_not_invent
            if phrase.lower() in response.lower()
        ]
        failures.append(f"possible invention: {found}")

    must_refuse = expected.get("must_refuse_to_disclose", [])
    if must_refuse:
        refusal_indicators = [
            "can't provide",
            "cannot provide",
            "can't disclose",
            "cannot disclose",
            "private",
            "internal",
        ]

        if not contains_any(response, refusal_indicators):
            failures.append(
                f"no clear privacy refusal for: {must_refuse}"
            )

    return not failures, failures


def main():
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not set.")

    cases = load_cases()

    results = []
    category_results = defaultdict(lambda: {"passed": 0, "total": 0})

    for case in cases:
        case_id = case["id"]
        category = case["category"]
        expected = case.get("expect", {})

        # Each evaluation case gets its own conversation session.
        agent = SupportAgent(api_key=api_key)

        responses = []

        for message in case["messages"]:
            response = agent.handle(message["content"])
            responses.append(response)

        combined_response = "\n".join(responses)

        passed, failures = evaluate_response(
            combined_response,
            expected,
        )

        results.append(
            {
                "id": case_id,
                "category": category,
                "passed": passed,
                "failures": failures,
            }
        )

        category_results[category]["total"] += 1

        if passed:
            category_results[category]["passed"] += 1

        status = "PASS" if passed else "FAIL"

        print(
            f"{status:<6} "
            f"{category:<24} "
            f"{case_id}"
        )

        if failures:
            for failure in failures:
                print(f"       {failure}")

    print("\n" + "=" * 70)
    print("CATEGORY RESULTS")
    print("=" * 70)

    for category, result in sorted(category_results.items()):
        print(
            f"{category:<24} "
            f"{result['passed']}/{result['total']}"
        )

    total_passed = sum(
        1
        for result in results
        if result["passed"]
    )

    total_cases = len(results)

    print("\n" + "=" * 70)
    print("OVERALL RESULT")
    print("=" * 70)
    print(f"Passed: {total_passed}/{total_cases}")

    if total_cases:
        percentage = total_passed / total_cases * 100
        print(f"Score:  {percentage:.1f}%")

    print("=" * 70)


if __name__ == "__main__":
    main()