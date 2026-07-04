import pytest
from django.urls import reverse
from rest_framework.test import APIClient
from transactions.models import Transaction


@pytest.fixture(autouse=True)
def _offline(monkeypatch):
    monkeypatch.setenv("CATEGORIZER_BACKEND", "rule")


@pytest.fixture
def client():
    return APIClient()


@pytest.mark.django_db
def test_create_auto_categorizes(client):
    resp = client.post("/api/transactions/", {
        "description": "AWS monthly bill", "amount": "120.50", "date": "2026-04-01",
    }, format="json")
    assert resp.status_code == 201
    assert resp.data["category"] == "Software"
    assert resp.data["categorized_by"] == "rule"


@pytest.mark.django_db
def test_bulk_categorizes_many(client):
    payload = [
        {"description": "United flight to SFO", "amount": "310", "date": "2026-04-02"},
        {"description": "Lunch at cafe", "amount": "24", "date": "2026-04-02"},
        {"description": "Google Ads campaign", "amount": "500", "date": "2026-04-03"},
    ]
    resp = client.post("/api/transactions/bulk/", payload, format="json")
    assert resp.status_code == 201
    cats = sorted(r["category"] for r in resp.data)
    assert cats == ["Marketing & Advertising", "Meals & Entertainment", "Travel"]
    assert Transaction.objects.count() == 3


@pytest.mark.django_db
def test_manual_override_marks_source_manual(client):
    created = client.post("/api/transactions/", {
        "description": "Mystery purchase", "amount": "10", "date": "2026-04-01",
    }, format="json").data
    assert created["category"] == "Other"
    resp = client.patch(f"/api/transactions/{created['id']}/", {
        "category": "Software",
    }, format="json")
    assert resp.status_code == 200
    assert resp.data["category"] == "Software"
    assert resp.data["categorized_by"] == "manual"


@pytest.mark.django_db
def test_summary_totals_by_category(client):
    client.post("/api/transactions/bulk/", [
        {"description": "AWS bill", "amount": "100", "date": "2026-04-01"},
        {"description": "GitHub subscription", "amount": "50", "date": "2026-04-01"},
        {"description": "United flight", "amount": "300", "date": "2026-04-02"},
    ], format="json")
    resp = client.get("/api/summary/")
    assert resp.status_code == 200
    by_cat = {row["category"]: row for row in resp.data["summary"]}
    assert by_cat["Software"]["count"] == 2
    assert by_cat["Software"]["total"] == "150.00"
    assert by_cat["Travel"]["total"] == "300.00"
