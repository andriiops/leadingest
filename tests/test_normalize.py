"""Tests for normalize."""

from leadingest.normalize import (
    normalize_email,
    normalize_lead,
    normalize_name,
    normalize_phone,
    normalize_source,
)


def test_normalize_email_lower_strip():
    assert normalize_email("  Alice@Example.COM ") == "alice@example.com"


def test_normalize_phone_digits_and_country():
    assert normalize_phone("+1 (555) 123-4567") == "5551234567"
    assert normalize_phone("555-123-4567") == "5551234567"


def test_normalize_name_title():
    assert normalize_name("  alice JOHNSON ") == "Alice Johnson"


def test_normalize_source_default():
    assert normalize_source(None) == "unknown"
    assert normalize_source(" Website ") == "website"


def test_normalize_lead_aliases():
    lead = normalize_lead(
        {"Full_Name": "jane doe", "E-mail": "JANE@X.IO", "Mobile": "555.111.2222", "utm_source": "Ads"},
        default_source="csv",
    )
    assert lead.name == "Jane Doe"
    assert lead.email == "jane@x.io"
    assert lead.phone == "5551112222"
    assert lead.source == "ads"
