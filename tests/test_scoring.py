"""Tests for scoring rules."""

from leadingest.models import Lead
from leadingest.scoring import apply_scores, score_lead


RULES = {
    "base": 10,
    "has_email": 20,
    "has_phone": 15,
    "has_name": 10,
    "source_bonus": {"referral": 30, "website": 25, "default": 0},
}


def test_score_full_referral():
    lead = Lead(name="Ann", email="a@x.com", phone="555", source="referral")
    assert score_lead(lead, RULES) == 10 + 20 + 15 + 10 + 30


def test_score_email_only():
    lead = Lead(name="", email="a@x.com", phone="", source="unknown")
    assert score_lead(lead, RULES) == 10 + 20


def test_apply_scores_mutates():
    leads = [Lead(name="X", email="x@y.z", phone="", source="website")]
    apply_scores(leads, RULES)
    assert leads[0].score == 10 + 20 + 10 + 25
