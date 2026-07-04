import pytest
from transactions.categorizer import rule_categorize, categorize


@pytest.mark.parametrize("description,expected", [
    ("AWS monthly bill", "Software"),
    ("GitHub Team subscription", "Software"),
    ("Lunch at the corner cafe", "Meals & Entertainment"),
    ("United Airlines flight to SFO", "Travel"),
    ("Staples printer ink", "Office Supplies"),
    ("Google Ads campaign", "Marketing & Advertising"),
    ("Comcast internet", "Utilities"),
    ("Attorney retainer", "Professional Services"),
    ("Contractor invoice - 1099", "Payroll & Contractors"),
    ("Mystery purchase xyz", "Other"),
])
def test_rule_categorize_matches_expected(description, expected):
    assert rule_categorize(description) == expected


def test_categorize_uses_rule_backend_offline(monkeypatch):
    # With no API key and no explicit backend, categorize() must stay offline.
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("CATEGORIZER_BACKEND", raising=False)
    category, source = categorize("AWS invoice", amount=42)
    assert category == "Software"
    assert source == "rule"


def test_llm_failure_falls_back_to_rule(monkeypatch):
    # Force llm backend but make the LLM path raise; must fall back cleanly.
    monkeypatch.setenv("CATEGORIZER_BACKEND", "llm")
    import transactions.categorizer as c

    def boom(*args, **kwargs):
        raise RuntimeError("no network")

    monkeypatch.setattr(c, "llm_categorize", boom)
    category, source = c.categorize("Comcast internet", amount=80)
    assert category == "Utilities"
    assert source == "rule"
