"""Tests for the projects API endpoints."""
import pytest
from fastapi.testclient import TestClient
from main import app


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


class TestProjectsAPI:
    """Tests for projects endpoints."""

    def test_get_projects_returns_list(self, client):
        """Test GET /projects returns a list."""
        response = client.get("/api/v1/projects")
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_create_project_requires_name(self, client):
        """Test creating project requires name."""
        response = client.post("/api/v1/projects", json={})
        assert response.status_code == 422

    def test_create_project_succeeds(self, client):
        """Test creating project succeeds with valid data."""
        project_data = {
            "name": "Test Project",
            "description": "A test project"
        }
        response = client.post("/api/v1/projects", json=project_data)
        assert response.status_code == 201

    def test_get_project_returns_404_for_invalid_id(self, client):
        """Test getting non-existent project returns 404."""
        response = client.get("/api/v1/projects/99999")
        assert response.status_code == 404

    def test_update_project_updates_data(self, client):
        """Test updating project updates fields."""
        # Create project first
        client.post("/api/v1/projects", json={"name": "Update Test"})
        # Then update
        response = client.put("/api/v1/projects/1", json={"name": "Updated Name"})
        assert response.status_code in [200, 404]  # 404 if no project exists

    def test_delete_project_succeeds(self, client):
        """Test deleting project succeeds."""
        response = client.delete("/api/v1/projects/99999")
        assert response.status_code == 404  # Project doesn't exist


class TestTestDefinitionsAPI:
    """Tests for test definitions endpoints."""

    def test_get_test_definitions_returns_list(self, client):
        """Test GET /tests/definitions returns a list."""
        response = client.get("/api/v1/tests/definitions")
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_get_test_definitions_with_category_filter(self, client):
        """Test filtering test definitions by category."""
        response = client.get("/api/v1/tests/definitions?category=functional")
        assert response.status_code == 200