import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.app import models  # noqa: F401 - register SQLAlchemy models
from backend.app.core.database import Base, get_db
from backend.app.main import app


@pytest.fixture()
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def test_api_health(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_list_dishes_returns_mock_dish_library(client):
    response = client.get("/api/dishes")

    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 5
    assert {"name", "category", "price", "calories", "protein", "tags", "allergens"}.issubset(
        data[0].keys()
    )


def test_generate_read_and_approve_plan(client):
    generate_response = client.post(
        "/api/plans/generate",
        json={
            "people_count": 4,
            "days": 1,
            "budget": 160,
            "dietary_restrictions": [],
            "tags": ["high_protein"],
        },
    )

    assert generate_response.status_code == 201
    generated = generate_response.json()
    assert generated["status"] == "ready"
    assert generated["people_count"] == 4
    assert generated["needs_human_review"] is False
    assert "planned_days" in generated["menu_plan"]
    assert generated["inventory_result"]["lines"]
    assert "# Catering Menu Plan" in generated["exported_plan"]

    plan_id = generated["id"]
    read_response = client.get(f"/api/plans/{plan_id}")

    assert read_response.status_code == 200
    assert read_response.json()["id"] == plan_id

    approve_response = client.post(f"/api/plans/{plan_id}/approve")

    assert approve_response.status_code == 200
    assert approve_response.json()["status"] == "approved"

    approved_read_response = client.get(f"/api/plans/{plan_id}")
    assert approved_read_response.json()["status"] == "approved"


def test_generate_plan_with_budget_overrun_requires_review(client):
    response = client.post(
        "/api/plans/generate",
        json={
            "people_count": 4,
            "days": 1,
            "budget": 50,
            "dietary_restrictions": [],
            "tags": ["high_protein"],
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["status"] == "pending_review"
    assert data["needs_human_review"] is True
    assert "Budget exceeded" in data["review_reason"]


def test_generate_plan_relaxes_over_strict_preferences(client):
    response = client.post(
        "/api/plans/generate",
        json={
            "people_count": 4,
            "days": 1,
            "budget": 160,
            "dietary_restrictions": [],
            "tags": ["low_fat", "vegetarian"],
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["menu_plan"]["planned_days"]


def test_read_missing_plan_returns_404(client):
    response = client.get("/api/plans/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Plan not found."


def test_openapi_contains_plan_routes(client):
    response = client.get("/openapi.json")

    assert response.status_code == 200
    paths = response.json()["paths"]
    assert "/api/plans/generate" in paths
    assert "/api/plans/{plan_id}" in paths
    assert "/api/plans/{plan_id}/approve" in paths
    assert "/api/dishes" in paths
