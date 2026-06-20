"""Query routing service that determines the relevant knowledge base."""

from typing import List, Tuple

from app.logging_config import get_logger

logger = get_logger(__name__)

KEYWORD_MAP: List[Tuple[List[str], str]] = [
    (
        [
            "laptop",
            "thinkpad",
            "bios",
            "notebook",
            "keyboard",
            "trackpad",
            "inspiron",
            "xps",
            "macbook",
            "hard drive",
            "ssd",
            "ram",
            "screen flicker",
        ],
        "laptops",
    ),
    (
        [
            "phone",
            "galaxy",
            "iphone",
            "pixel",
            "overheat",
            "charging",
            "screen",
            "battery drain",
            "mobile",
            "smartphone",
            "s25",
            "s24",
            "ios",
            "android",
            "call drop",
        ],
        "phones",
    ),
    (
        [
            "software",
            "license",
            "login",
            "mfa",
            "subscription",
            "activation",
            "account",
            "password",
            "2fa",
            "otp",
            "auth",
            "authenticator",
            "billing",
            "renewal",
        ],
        "software",
    ),
]


def route_query(query: str) -> str:
    """Determine the most relevant knowledge base for a query.

    Uses keyword matching to score each knowledge base category.

    Args:
        query: The user's input message.

    Returns:
        Name of the best-matching knowledge base ('laptops', 'phones', or 'software').
    """
    query_lower = query.lower()
    best_kb: str = "laptops"
    best_score: int = 0

    for keywords, kb in KEYWORD_MAP:
        score = sum(1 for kw in keywords if kw in query_lower)
        if score > best_score:
            best_score = score
            best_kb = kb

    logger.debug("Routed query to '%s' (score=%d)", best_kb, best_score)
    return best_kb
