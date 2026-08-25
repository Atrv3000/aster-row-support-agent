import json
from pathlib import Path


ORDERS_FILE = Path(__file__).resolve().parent.parent / "data" / "orders.json"


def load_orders() -> dict:
    with open(ORDERS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def lookup_order(order_id: str) -> dict:
    order_id = order_id.strip().upper()

    if not order_id:
        return {
            "found": False,
            "error": "Order ID is required.",
        }

    data = load_orders()

    for order in data["orders"]:
        if order["order_id"].upper() == order_id:
            result = {
                "found": True,
                "order_id": order["order_id"],
                "status": order["status"],
                "status_updated_at": order["status_updated_at"],
                "carrier": order["carrier"],
                "tracking_number": order["tracking_number"],
                "estimated_delivery": order["estimated_delivery"],
                "customer_safe_message": order["customer_safe_message"],
                "items": [
                    {
                        "name": item["name"],
                        "quantity": item["quantity"],
                    }
                    for item in order["items"]
                ],
            }

            # Never expose stale delivery information for cancelled orders.
            if result["status"] == "cancelled":
                result["carrier"] = None
                result["tracking_number"] = None
                result["estimated_delivery"] = None

            return result

    return {
        "found": False,
        "order_id": order_id,
        "error": "Order not found.",
    }