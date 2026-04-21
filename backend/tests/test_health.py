"""Tests for health endpoints."""

import pytest


def test_health_check(client):
    """Test health check endpoint."""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["service"] == "marketplace-api"


def test_readiness_check(client):
    """Test readiness check endpoint."""
    response = client.get("/api/v1/ready")
    assert response.status_code == 200
    assert response.json()["ready"] is True


def test_root_endpoint(client):
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()


def test_admin_overview_default(client):
    """Test admin overview endpoint with default params."""
    response = client.get("/api/v1/admin/overview")
    assert response.status_code == 200
    data = response.json()
    assert "highlights" in data
    assert "sidebar_items" in data
    assert "quick_actions" in data
    assert "metric_cards" in data
    assert "alerts" in data
    assert "queues" in data
    assert "tenants" in data
    assert "pagination" in data


def test_admin_overview_with_status_filter(client):
    """Test admin overview with status filter."""
    response = client.get("/api/v1/admin/overview?status=active")
    assert response.status_code == 200
    data = response.json()
    assert data["pagination"]["page"] == 1
    for tenant in data["tenants"]:
        assert tenant["status"] == "Ativa"


def test_admin_overview_with_tenant_search(client):
    """Test admin overview with tenant search."""
    response = client.get("/api/v1/admin/overview?tenant=Horizonte")
    assert response.status_code == 200
    data = response.json()
    for tenant in data["tenants"]:
        assert "Horizonte" in tenant["name"]


def test_admin_overview_quick_actions_follow_current_filters(client):
    """Test that quick actions deep-links preserve filters."""
    response = client.get("/api/v1/admin/overview?status=attention&page_size=20&sort_by=gmv&sort_dir=desc")
    assert response.status_code == 200
    data = response.json()
    
    # Check that quick_actions are present
    assert len(data["quick_actions"]) > 0
    
    # Verify first quick action href contains preserved params
    first_action_href = data["quick_actions"][0]["href"]
    assert "status=" in first_action_href
    assert "page_size=20" in first_action_href
    assert "sort_by=gmv" in first_action_href
    assert "sort_dir=desc" in first_action_href
    assert "page=1" in first_action_href  # page should reset to 1


def test_admin_overview_alerts_have_required_fields(client):
    """Test that all alerts have required action fields."""
    response = client.get("/api/v1/admin/overview")
    assert response.status_code == 200
    data = response.json()
    
    for alert in data["alerts"]:
        assert "action_label" in alert
        assert "action_href" in alert
        assert "runbook_key" in alert
        assert alert["action_label"]  # Must not be empty
        assert alert["action_href"]  # Must not be empty
        assert alert["runbook_key"]  # Must not be empty


def test_admin_overview_pagination(client):
    """Test pagination parameters."""
    response = client.get("/api/v1/admin/overview?page=1&page_size=5")
    assert response.status_code == 200
    data = response.json()
    assert data["pagination"]["page"] == 1
    assert data["pagination"]["page_size"] == 5


def test_admin_overview_sorting(client):
    """Test sorting parameters."""
    response = client.get("/api/v1/admin/overview?sort_by=gmv&sort_dir=desc")
    assert response.status_code == 200
    data = response.json()
    assert data["pagination"]["sort_by"] == "gmv"
    assert data["pagination"]["sort_dir"] == "desc"
