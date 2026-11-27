import json
import pytest
from unittest.mock import patch
from pydantic import ValidationError
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ticket_extractor import TicketInfo, validate_ticket, extract_with_retry

def test_ticket_info_valid():
    ticket = TicketInfo(
        customer_name="Arun",
        product="Laptop",
        issue_type="Power issue",
        urgency=5,
        summary="Laptop is not turning on"
    )

    assert ticket.urgency == 5
    assert ticket.customer_name == "Arun"

def test_invalid_urgency():
    invalid_data = {
        "customer_name": "Arun",
        "product": "Laptop",
        "issue_type": "Power issue",
        "urgency": 6,
        "summary": "Laptop is not working"
    }

    with pytest.raises(ValidationError):
        TicketInfo(**invalid_data)    

def test_extract_with_retry_failure():
    with patch(
        "ticket_extractor.extract_ticket",
        return_value='{"customer_name": "Test"}'
    ):
        result = extract_with_retry("Test customer ticket")

    assert result == {
        "success": False,
        "message": "Failed after 3 attempts"
    }        