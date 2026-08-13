"""
Tests for the Task API.

These tests run against a real PostgreSQL instance (not mocked), because
in CI we spin up a Postgres service container alongside the tests. This
keeps the tests close to real conditions.

Required environment variables before running (already set in CI, and
have sane local defaults matching docker-compose.yml):
    DB_USER, DB_PASSWORD, DB_HOST, DB_PORT, DB_NAME
"""
import pytest

from app import app as flask_app, Task, SessionLocal


@pytest.fixture()
def client():
    flask_app.config.update({"TESTING": True})
    with flask_app.test_client() as test_client:
        yield test_client


@pytest.fixture(autouse=True)
def clean_database():
    """Wipe the tasks table before every test so tests don't interfere
    with each other."""
    session = SessionLocal()
    try:
        session.query(Task).delete()
        session.commit()
    finally:
        session.close()
    yield


def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_get_tasks_empty(client):
    response = client.get("/tasks")
    assert response.status_code == 200
    assert response.get_json() == []


def test_create_task(client):
    response = client.post("/tasks", json={"title": "Write tests", "description": "For the CI pipeline"})
    assert response.status_code == 201
    data = response.get_json()
    assert data["title"] == "Write tests"
    assert data["description"] == "For the CI pipeline"
    assert data["done"] is False
    assert "id" in data


def test_create_task_without_title_fails(client):
    response = client.post("/tasks", json={"description": "Missing title"})
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_get_single_task(client):
    created = client.post("/tasks", json={"title": "Read a book"}).get_json()
    response = client.get(f"/tasks/{created['id']}")
    assert response.status_code == 200
    assert response.get_json()["title"] == "Read a book"


def test_get_nonexistent_task_returns_404(client):
    response = client.get("/tasks/99999")
    assert response.status_code == 404


def test_update_task(client):
    created = client.post("/tasks", json={"title": "Old title"}).get_json()
    response = client.put(f"/tasks/{created['id']}", json={"title": "New title", "done": True})
    assert response.status_code == 200
    data = response.get_json()
    assert data["title"] == "New title"
    assert data["done"] is True


def test_update_nonexistent_task_returns_404(client):
    response = client.put("/tasks/99999", json={"title": "Nope"})
    assert response.status_code == 404


def test_delete_task(client):
    created = client.post("/tasks", json={"title": "To delete"}).get_json()
    response = client.delete(f"/tasks/{created['id']}")
    assert response.status_code == 200

    follow_up = client.get(f"/tasks/{created['id']}")
    assert follow_up.status_code == 404


def test_delete_nonexistent_task_returns_404(client):
    response = client.delete("/tasks/99999")
    assert response.status_code == 404


def test_list_multiple_tasks(client):
    client.post("/tasks", json={"title": "Task A"})
    client.post("/tasks", json={"title": "Task B"})
    response = client.get("/tasks")
    assert response.status_code == 200
    assert len(response.get_json()) == 2