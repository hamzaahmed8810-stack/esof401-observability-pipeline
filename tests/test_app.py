from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_get_tasks():
    response = client.get("/tasks")
    assert response.status_code == 200
    assert "tasks" in response.json()

def test_create_and_delete_task():
    create_res = client.post("/tasks", json={"title": "Test CI/CD Pipeline", "done": False})
    assert create_res.status_code == 201
    task_id = create_res.json()["id"]

    del_res = client.delete(f"/tasks/{task_id}")
    assert del_res.status_code == 200

def test_delete_missing_task_returns_404():
    response = client.delete("/tasks/9999")
    assert response.status_code == 404