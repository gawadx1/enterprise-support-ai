"""Warranty checking tool for enterprise products."""

from typing import Dict

from app.logging_config import get_logger

logger = get_logger(__name__)

WARRANTY_DATA: Dict[str, str] = {
    "galaxy s25": "2 years manufacturer warranty",
    "galaxy s24": "2 years manufacturer warranty",
    "iphone 16": "1 year limited warranty",
    "iphone 15": "1 year limited warranty",
    "pixel 9": "2 years manufacturer warranty",
    "pixel 8": "2 years manufacturer warranty",
    "thinkpad x1": "3 years on-site warranty",
    "thinkpad t14": "3 years on-site warranty",
    "thinkpad p16": "3 years depot warranty",
    "macbook pro": "1 year limited warranty + 3 years AppleCare+ optional",
    "macbook air": "1 year limited warranty + 3 years AppleCare+ optional",
    "inspiron 16": "1 year hardware warranty",
    "xps 15": "1 year hardware warranty",
}


def check_warranty(product_name: str) -> str:
    """Look up warranty information for a given product name.

    Args:
        product_name: The name of the product to check.

    Returns:
        Warranty string description or a default warranty message.
    """
    product_lower = product_name.strip().lower()
    for key, warranty in WARRANTY_DATA.items():
        if key in product_lower or product_lower in key:
            logger.info("Warranty found for '%s': %s", product_name, warranty)
            return warranty
    logger.info("No specific warranty found for '%s', returning default", product_name)
    return "Standard 1 year warranty applies"
