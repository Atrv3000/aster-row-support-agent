import re


ORDER_KEYWORDS = {
    "order",
    "delivery",
    "delivered",
    "shipment",
    "shipped",
    "tracking",
    "track",
    "package",
    "parcel",
    "arrive",
    "arrival",
}


def looks_like_order_question(message: str) -> bool:
    text = message.lower()

    # An explicit order ID is always an order lookup.
    if re.search(r"\bord-\d+\b", text):
        return True

    # Only treat whole words as order-related signals.
    words = set(re.findall(r"\b[a-z]+\b", text))

    return bool(words & ORDER_KEYWORDS)