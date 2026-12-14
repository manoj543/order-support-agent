from langchain.tools import tool

# A fixed snapshot keeps every example reproducible.
ORDERS = {
    "1042": {"item": "Desk lamp", "category": "home", "status": "delivered", "days_since_delivery": 5},
    "1043": {"item": "Cotton shirt", "category": "clothing", "status": "in transit"},
    "1044": {"item": "Coffee mug", "category": "home", "status": "delivered", "days_since_delivery": 18},
}
RETURN_WINDOWS = {"home": 14, "clothing": 30}


@tool
def get_order(order_id: str) -> dict:
    """Look up one sample order by its numeric order ID."""
    order_id = order_id.strip().removeprefix("#")
    if order_id not in ORDERS:
        return {"found": False, "order_id": order_id}
    return {"found": True, "order_id": order_id, **ORDERS[order_id]}


@tool
def get_return_policy(category: str) -> dict:
    """Look up the inclusive return window in days after delivery for a category."""
    days = RETURN_WINDOWS.get(category.strip().lower())
    return {"category": category, "window_days_after_delivery": days, "found": days is not None}
