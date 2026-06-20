"""Support ticket creation tool."""

import random
import string
from typing import Dict

from app.logging_config import get_logger

logger = get_logger(__name__)


def generate_ticket_id() -> str:
    """Generate a random ticket ID in format TKT followed by 8 alphanumeric chars."""
    return "TKT" + "".join(random.choices(string.ascii_uppercase + string.digits, k=8))


def create_ticket(issue: str) -> Dict[str, str]:
    """Create a new support ticket with a generated ID.

    Args:
        issue: Description of the support issue.

    Returns:
        Dictionary with ticket_id, status, and issue.
    """
    ticket_id = generate_ticket_id()
    logger.info("Ticket created: %s for issue: %s", ticket_id, issue[:50])
    return {
        "ticket_id": ticket_id,
        "status": "created",
        "issue": issue,
    }
