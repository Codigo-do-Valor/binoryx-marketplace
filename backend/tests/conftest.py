"""Test fixtures and configuration."""

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    """Test client fixture."""
    return TestClient(app)


@pytest.fixture
def sample_user():
    """Sample user data."""
    return {
        "email": "test@example.com",
        "password": "test_password_123",
        "full_name": "Test User",
    }


@pytest.fixture
def sample_product():
    """Sample product data."""
    return {
        "name": "Test Product",
        "description": "A test product",
        "price_cents": 10000,  # R$ 100.00
    }
