"""Order status checking tool (mock implementation)."""

import random
from typing import Dict, List

from app.logging_config import get_logger

logger = get_logger(__name__)

ORDER_STATUSES: Dict[str, str] = {
    "ORD-2024-001": "Shipped - estimated delivery in 3 days",
    "ORD-2024-002": "Processing - being prepared for shipment",
    "ORD-2024-003": "Delivered - signed by customer",
    "ORD-2024-004": "Cancelled - refund processed",
    "ORD-2024-005": "Out for delivery - arriving today",
}

FAKE_STATUSES: List[str] = [
    "Shipped - estimated delivery in 5-7 business days",
    "Processing - awaiting inventory",
    "Delivered - left at front desk",
    "In transit - on schedule",
    "Preparing order - estimated ship in 2 days",
]


def check_order_status(order_id: str) -> str:
    """Check the status of a given order ID.

    Args:
        order_id: The order identifier to look up.

    Returns:
        A human-readable order status string.
    """
    order_id_clean = order_id.strip().upper()
    if order_id_clean in ORDER_STATUSES:
        logger.info("Order status found for '%s'", order_id_clean)
        return ORDER_STATUSES[order_id_clean]

    status = random.choice(FAKE_STATUSES)
    logger.info("Order '%s' not in records, returning mock status", order_id_clean)
    return status
