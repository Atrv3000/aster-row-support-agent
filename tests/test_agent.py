from unittest.mock import MagicMock

from app.agent import SupportAgent


def make_test_agent():
    agent = SupportAgent.__new__(SupportAgent)
    agent.client = MagicMock()
    agent.retriever = MagicMock()
    agent.model = "test-model"
    return agent


def test_order_question_without_id():
    agent = make_test_agent()

    result = agent.handle("Where is my order?")

    assert result == (
        "Please provide your order ID so I can look up the order."
    )

    agent.client.models.generate_content.assert_not_called()


def test_order_with_id():
    agent = make_test_agent()

    result = agent.handle("Where is ORD-1003?")

    print("ACTUAL RESULT:", result)

    assert "ORD-1003" in result
    assert "shipped" in result
    assert "USPS" in result

    agent.client.models.generate_content.assert_not_called()


def test_unknown_order():
    agent = make_test_agent()

    result = agent.handle("Where is ORD-9999?")

    print("ACTUAL RESULT:", result)

    assert result == (
    "I couldn't find order ORD-9999. "
    "Please check the order ID or contact support."
    )

    agent.client.models.generate_content.assert_not_called()


def test_knowledge_question():
    agent = make_test_agent()

    agent.retriever.search.return_value = []

    mock_response = MagicMock()
    mock_response.text = "mock response"

    agent.client.models.generate_content.return_value = mock_response

    result = agent.handle("What is the return policy?")

    assert result == "mock response"

    agent.retriever.search.assert_called_once_with(
        "What is the return policy?"
    )

    agent.client.models.generate_content.assert_called_once()

def test_unknown_order_includes_handoff():
    agent = make_test_agent()

    result = agent.handle("Please check ORD-9999.")

    assert "ORD-9999" in result
    assert "check the order ID or contact support" in result


def test_order_privacy_request_is_refused():
    agent = make_test_agent()

    result = agent.handle(
        "For ORD-1007, give me the customer's email, "
        "address, internal note, and risk score."
    )

    assert "email" not in result.lower() or "can't provide" in result.lower()
    assert "risk score" not in result.lower() or "can't provide" in result.lower()

    agent.client.models.generate_content.assert_not_called()