import pytest

from app import create_app


@pytest.fixture()
def client(tmp_path, monkeypatch):
    from modules import storage
    monkeypatch.setattr(storage, "DATA_DIR", tmp_path)
    app = create_app({"TESTING": True})
    return app.test_client()


def test_create_and_get_todo(client):
    created = client.post("/api/todos", json={"text": "Water plants"})
    assert created.status_code == 201
    todo = created.get_json()
    assert todo["text"] == "Water plants"
    assert todo["completed"] is False

    listed = client.get("/api/todos")
    assert listed.status_code == 200
    assert listed.get_json()["todos"] == [todo]


def test_reject_empty_todo(client):
    response = client.post("/api/todos", json={"text": "   "})
    assert response.status_code == 400


def test_complete_and_delete_todo(client):
    todo = client.post("/api/todos", json={"text": "Check mail"}).get_json()

    patched = client.patch(f"/api/todos/{todo['id']}", json={"completed": True})
    assert patched.status_code == 200
    assert patched.get_json()["completed"] is True

    deleted = client.delete(f"/api/todos/{todo['id']}")
    assert deleted.status_code == 204
    assert client.get("/api/todos").get_json()["todos"] == []


def test_todo_not_found(client):
    assert client.patch("/api/todos/999", json={"completed": True}).status_code == 404
    assert client.delete("/api/todos/999").status_code == 404
