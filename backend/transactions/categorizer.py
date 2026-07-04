"""Expense categorization with a swappable backend.

- "rule": deterministic keyword rules. No network, used for tests/CI and as the
  fallback whenever the LLM path is unavailable or returns something invalid.
- "llm": Anthropic Messages API, constrained to the allowed category list.

Backend is chosen by CATEGORIZER_BACKEND (rule|llm). If unset, it uses the LLM
when ANTHROPIC_API_KEY is present, otherwise the rule engine.
"""
import os
from .models import CATEGORIES

# description keyword -> category. First match wins.
_RULES = [
    (("aws", "gcp", "azure", "github", "figma", "notion", "slack", "zoom", "adobe", "saas", "subscription", "license"), "Software"),
    (("restaurant", "cafe", "coffee", "starbucks", "lunch", "dinner", "doordash", "uber eats", "grubhub", "bar "), "Meals & Entertainment"),
    (("flight", "airline", "hotel", "airbnb", "uber", "lyft", "taxi", "train", "rental car", "baggage"), "Travel"),
    (("staples", "paper", "printer", "ink", "desk", "chair", "supplies", "stationery"), "Office Supplies"),
    (("google ads", "facebook ads", "meta ads", "linkedin ads", "marketing", "advertis", "seo", "campaign"), "Marketing & Advertising"),
    (("electric", "water bill", "internet", "comcast", "verizon", "at&t", "utility", "phone bill"), "Utilities"),
    (("legal", "attorney", "accountant", "cpa", "consulting", "consultant", "bookkeeping", "tax prep"), "Professional Services"),
    (("payroll", "contractor", "freelancer", "salary", "wages", "1099"), "Payroll & Contractors"),
]


def rule_categorize(description: str, merchant: str = "") -> str:
    text = f"{description} {merchant}".lower()
    for keywords, category in _RULES:
        if any(k in text for k in keywords):
            return category
    return "Other"


def _build_prompt(description: str, merchant: str, amount) -> str:
    options = "\n".join(f"- {c}" for c in CATEGORIES)
    return (
        "You categorize a single business expense into exactly one category.\n"
        f"Allowed categories:\n{options}\n\n"
        f"Expense description: {description}\n"
        f"Merchant: {merchant or 'unknown'}\n"
        f"Amount: {amount}\n\n"
        "Reply with only the category name, exactly as written above, and nothing else."
    )


def llm_categorize(description: str, merchant: str, amount) -> str:
    """Call the Anthropic API. Raises on any failure so the caller can fall back."""
    from anthropic import Anthropic

    model = os.environ.get("ANTHROPIC_MODEL", "claude-haiku-4-5-20251001")
    client = Anthropic()
    resp = client.messages.create(
        model=model,
        max_tokens=20,
        messages=[{"role": "user", "content": _build_prompt(description, merchant, amount)}],
    )
    answer = resp.content[0].text.strip()
    # Constrain to the allowed set; case-insensitive match.
    for c in CATEGORIES:
        if answer.lower() == c.lower():
            return c
    raise ValueError(f"LLM returned an unknown category: {answer!r}")


def _active_backend() -> str:
    backend = os.environ.get("CATEGORIZER_BACKEND", "").lower()
    if backend in ("rule", "llm"):
        return backend
    return "llm" if os.environ.get("ANTHROPIC_API_KEY") else "rule"


def categorize(description: str, merchant: str = "", amount=0):
    """Return (category, source). Falls back to the rule engine on any LLM error."""
    if _active_backend() == "llm":
        try:
            return llm_categorize(description, merchant, amount), "llm"
        except Exception:
            return rule_categorize(description, merchant), "rule"
    return rule_categorize(description, merchant), "rule"
