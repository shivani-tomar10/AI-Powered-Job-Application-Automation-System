
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.database import Base
from backend.main import app, get_db
from backend.models.job_application import JobApplication


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )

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
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def test_root_endpoint(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_analyze_job_validation(client):
    response = client.post(
        "/ai/analyze-job",
        json={"job_description": "Too short"},
    )

    assert response.status_code == 422


def test_categorize_job_validation(client):
    response = client.post(
        "/ai/categorize-job",
        json={"job_description": "Too short"},
    )

    assert response.status_code == 422


def test_create_application(client):
    payload = {
        "company_name": "Test Company",
        "job_title": "AI/ML Engineer Intern",
        "job_url": "https://example.com/job/1",
        "location": "Remote",
        "status": "Applied",
    }

    response = client.post("/applications", json=payload)

    assert response.status_code == 201
    assert response.json()["company_name"] == "Test Company"
    assert response.json()["job_title"] == "AI/ML Engineer Intern"


def test_get_applications(client):
    response = client.get("/applications")

    assert response.status_code == 200
    assert response.json()["total"] == 0


def test_duplicate_application(client):
    payload = {
        "company_name": "Test Company",
        "job_title": "AI/ML Engineer Intern",
        "job_url": "https://example.com/job/1",
        "status": "Applied",
    }

    first_response = client.post("/applications", json=payload)
    second_response = client.post("/applications", json=payload)

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_update_application(client):
    payload = {
        "company_name": "Test Company",
        "job_title": "AI/ML Engineer Intern",
        "status": "Applied",
    }

    create_response = client.post("/applications", json=payload)
    application_id = create_response.json()["id"]

    response = client.patch(
        f"/applications/{application_id}",
        json={"status": "Interview"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "Interview"


def test_delete_application(client):
    payload = {
        "company_name": "Test Company",
        "job_title": "AI/ML Engineer Intern",
        "status": "Applied",
    }

    create_response = client.post("/applications", json=payload)
    application_id = create_response.json()["id"]

    response = client.delete(f"/applications/{application_id}")

    assert response.status_code == 200


def test_application_not_found(client):
    response = client.patch(
        "/applications/99999",
        json={"status": "Interview"},
    )

    assert response.status_code == 404
