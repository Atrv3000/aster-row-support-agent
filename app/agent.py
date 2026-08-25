from google import genai

from .orders import lookup_order
from .prompts import SYSTEM_PROMPT
from .retrieval import Retriever
from .router import looks_like_order_question


class SupportAgent:
    def __init__(
        self,
        api_key: str,
        model: str = "gemini-3.6-flash",
    ):
        self.client = genai.Client(api_key=api_key)
        self.model = model
        self.retriever = Retriever()

    def handle(self, message: str) -> str:
        if looks_like_order_question(message):
            return self._handle_order(message)

        return self._handle_knowledge(message)

    def _handle_order(self, message: str) -> str:
        import re

        privacy_terms = {
            "email",
            "address",
            "internal note",
            "internal notes",
            "risk score",
            "fraud review",
        }

        if any(term in message.lower() for term in privacy_terms):
            return (
                "I can't provide private customer information or internal "
                "support data such as email addresses, shipping addresses, "
                "internal notes, or risk scores. Please contact support if "
                "you need assistance with the order."
            )

        match = re.search(
            r"\bORD-\d+\b",
            message.upper(),
        )

        if not match:
            return (
                "Please provide your order ID so I can look up the order."
            )

        order_id = match.group(0)
        result = lookup_order(order_id)

        if not result["found"]:
            return (
                f"I couldn't find order {order_id}. "
                "Please check the order ID or contact support."
            )

        return (
            f"Order {result['order_id']} is currently "
            f"{result['status']}. "
            f"{result['customer_safe_message']}"
        )

    def _handle_knowledge(self, message: str) -> str:
        results = self.retriever.search(message)

        evidence = "\n\n".join(
            f"Source: {result.chunk.source}\n"
            f"Content:\n{result.chunk.text}"
            for result in results
        )

        prompt = f"""
{SYSTEM_PROMPT}

User question:
{message}

Retrieved evidence:
{evidence}

Answer the user's question using only the retrieved evidence.
If the evidence is insufficient, say so.

Include the relevant source filename and heading when answering.
"""

        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
        )

        return response.text