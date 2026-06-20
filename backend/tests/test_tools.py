"""Tests for support tools: warranty, ticket, and order status."""

import re

import pytest

from app.tools.warranty import check_warranty, WARRANTY_DATA
from app.tools.ticket import generate_ticket_id, create_ticket
from app.tools.order_status import check_order_status, ORDER_STATUSES


class TestWarrantyTool:
    """Test suite for the warranty checking tool."""

    def test_known_product_exact_match(self) -> None:
        result = check_warranty("Galaxy S25")
        assert result == "2 years manufacturer warranty"

    def test_known_product_case_insensitive(self) -> None:
        result = check_warranty("galaxy s25")
        assert result == "2 years manufacturer warranty"

    def test_known_product_partial_match(self) -> None:
        result = check_warranty("ThinkPad X1 Carbon Gen 11")
        assert result == "3 years on-site warranty"

    def test_unknown_product_returns_default(self) -> None:
        result = check_warranty("Unknown Device 3000")
        assert result == "Standard 1 year warranty applies"

    def test_empty_string_returns_default(self) -> None:
        result = check_warranty("")
        assert result == "Standard 1 year warranty applies"

    def test_all_warranty_data_accessible(self) -> None:
        for product, expected_warranty in WARRANTY_DATA.items():
            result = check_warranty(product)
            assert result == expected_warranty


class TestTicketTool:
    """Test suite for the ticket creation tool."""

    def test_generate_ticket_id_format(self) -> None:
        ticket_id = generate_ticket_id()
        assert ticket_id.startswith("TKT")
        assert len(ticket_id) == 11
        assert re.match(r"^TKT[A-Z0-9]{8}$", ticket_id)

    def test_generate_ticket_id_unique(self) -> None:
        ids = {generate_ticket_id() for _ in range(100)}
        assert len(ids) == 100

    def test_create_ticket_returns_dict(self) -> None:
        result = create_ticket("My phone is overheating")
        assert "ticket_id" in result
        assert "status" in result
        assert "issue" in result
        assert result["status"] == "created"
        assert result["issue"] == "My phone is overheating"

    def test_create_ticket_id_format(self) -> None:
        result = create_ticket("Test issue")
        assert re.match(r"^TKT[A-Z0-9]{8}$", result["ticket_id"])

    def test_create_ticket_empty_issue(self) -> None:
        result = create_ticket("")
        assert result["issue"] == ""
        assert result["status"] == "created"


class TestOrderStatusTool:
    """Test suite for the order status checking tool."""

    def test_known_order(self) -> None:
        for order_id, expected_status in ORDER_STATUSES.items():
            result = check_order_status(order_id)
            assert result == expected_status

    def test_unknown_order_returns_random(self) -> None:
        result = check_order_status("ORD-9999-999")
        assert isinstance(result, str)
        assert len(result) > 0

    def test_order_id_case_normalized(self) -> None:
        result = check_order_status("ord-2024-001")
        assert result == ORDER_STATUSES["ORD-2024-001"]

    def test_order_id_with_whitespace(self) -> None:
        result = check_order_status("  ORD-2024-002  ")
        assert result == ORDER_STATUSES["ORD-2024-002"]

    def test_empty_order_id(self) -> None:
        result = check_order_status("")
        assert isinstance(result, str)
        assert len(result) > 0
