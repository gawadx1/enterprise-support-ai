"""Tests for the query routing service."""

import pytest

from app.services.router import route_query


class TestQueryRouter:
    """Test suite for the knowledge base query router."""

    def test_laptop_query(self) -> None:
        assert route_query("My ThinkPad battery is draining fast") == "laptops"

    def test_phone_query(self) -> None:
        assert route_query("Galaxy S25 is overheating") == "phones"

    def test_software_query(self) -> None:
        assert route_query("License activation code not working") == "software"

    def test_multiple_keywords_phone_wins(self) -> None:
        assert route_query("iPhone charging port is broken") == "phones"

    def test_laptop_bios_query(self) -> None:
        assert route_query("How do I update BIOS on my laptop") == "laptops"

    def test_mfa_software_query(self) -> None:
        assert route_query("MFA authenticator app not working") == "software"

    def test_default_to_laptops(self) -> None:
        assert route_query("some completely unrelated query") == "laptops"

    def test_mixed_query_prefers_best_match(self) -> None:
        result = route_query("laptop license activation")
        assert result in ("laptops", "software")

    def test_empty_query_returns_default(self) -> None:
        assert route_query("") == "laptops"

    def test_case_insensitive(self) -> None:
        assert route_query("GALAXY OVERHEAT") == "phones"
        assert route_query("ThinkPad BIOS") == "laptops"

    def test_phone_overheat_variants(self) -> None:
        queries = ["phone overheating", "mobile overheating", "smartphone hot"]
        for q in queries:
            assert route_query(q) == "phones"

    def test_subscription_query(self) -> None:
        assert route_query("cancel my subscription") == "software"
