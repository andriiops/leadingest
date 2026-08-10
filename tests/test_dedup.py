"""Tests for deduplication."""

from leadingest.dedup import deduplicate
from leadingest.models import Lead


def test_dedup_by_email():
    leads = [
        Lead(name="A", email="a@x.com", phone="111"),
        Lead(name="A2", email="a@x.com", phone="222"),
        Lead(name="B", email="b@x.com", phone="333"),
    ]
    out = deduplicate(leads, by_email=True, by_phone=False)
    assert len(out) == 2
    assert out[0].name == "A"
    assert out[1].name == "B"


def test_dedup_by_phone():
    leads = [
        Lead(name="A", email="a@x.com", phone="5551234567"),
        Lead(name="B", email="b@x.com", phone="5551234567"),
    ]
    out = deduplicate(leads, by_email=False, by_phone=True)
    assert len(out) == 1
    assert out[0].email == "a@x.com"


def test_dedup_email_and_phone():
    leads = [
        Lead(name="A", email="a@x.com", phone="111"),
        Lead(name="DupEmail", email="a@x.com", phone="999"),
        Lead(name="DupPhone", email="c@x.com", phone="111"),
        Lead(name="Ok", email="d@x.com", phone="222"),
    ]
    out = deduplicate(leads, by_email=True, by_phone=True)
    assert [lead.name for lead in out] == ["A", "Ok"]
