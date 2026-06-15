"""
Tests for API Endpoints
"""
import pytest
from fastapi.testclient import TestClient
import sys
sys.path.append('.')

from src.api.app import app

client = TestClient(app)

class TestAPI:
    """Test cases for API endpoints"""
    
    def test_root_endpoint(self):
        response = client.get("/")
        assert response.status_code == 200
        assert "name" in response.json()
    
    def test_health_endpoint(self):
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
    
    def test_categories_endpoint(self):
        response = client.get("/api/v1/categories")
        assert response.status_code == 200
        assert "categories" in response.json()
    
    def test_recommend_endpoint(self):
        payload = {
            "user_preferences": {"preferred_categories": ["Soup"]},
            "user_allergies": [],
            "top_k": 5
        }
        response = client.post("/api/v1/recommend", json=payload)
        assert response.status_code == 200
        assert isinstance(response.json(), list)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])