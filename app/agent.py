import re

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

        # Per-session state. One SupportAgent instance = one conversation;
        # do not share an instance across different users/sessions.
        self.history: list[dict] = []
        self.last_order_id: str | None = None

    def handle(self, message: str) -> str:
        if looks_like_order_question(message):
            answer = self._handle_order(message)
        else:
            answer = self._handle_knowledge(message)

        self.history.append({"role": "user", "content": message})
        self.history.append({"role": "assistant", "content": answer})

        return answer

    def _handle_order(self, message: str) -> str:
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

        if match:
            order_id = match.group(0)
        elif self.last_order_id:
            order_id = self.last_order_id
        else:
            return (
                "Please provide your order ID so I can look up the order."
            )

        result = lookup_order(order_id)

        if not result["found"]:
            return (
                f"I couldn't find order {order_id}. "
                "Please check the order ID or contact support."
            )

        self.last_order_id = result["order_id"]

        return (
            f"Order {result['order_id']} is currently "
            f"{result['status']}. "
            f"{result['customer_safe_message']}"
        )

    def _handle_knowledge(self, message: str) -> str:
        # Pull in only the immediately preceding turn as context, so a
        # follow-up like "What about Canada?" can retrieve shipping
        # content, without dragging the whole session into every query.
        recent_turns = self.history[-2:]

        prior_user_content = " ".join(
            turn["content"]
            for turn in recent_turns
            if turn["role"] == "user"
        )

        search_query = (
            f"{prior_user_content} {message}".strip()
            if prior_user_content
            else message
        )

        results = self.retriever.search(search_query)

        evidence = "\n\n".join(
            f"Source: {result.chunk.source}\n"
            f"Content:\n{result.chunk.text}"
            for result in results
        )

        conversation_context = "\n".join(
            f"{turn['role']}: {turn['content']}"
            for turn in recent_turns
        )

        prompt = f"""
{SYSTEM_PROMPT}

Recent conversation (for resolving references like "it" or "what about X"):
{conversation_context or "(none — this is the first message)"}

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