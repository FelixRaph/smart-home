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


def test_existing_todo_json_is_preserved(client):
    from modules.storage import write_json

    existing = {"todos": [
        {"id": 1, "text": "Clean up room", "completed": False},
        {"id": 2, "text": "Shave", "completed": False},
    ]}
    write_json("todos.json", existing)

    response = client.get("/api/todos")
    assert response.status_code == 200
    assert response.get_json() == existing


def test_grocery_crud(client):
    created = client.post("/api/groceries", json={"name": "Milk", "quantity": "2 cartons"})
    assert created.status_code == 201
    grocery = created.get_json()
    assert grocery["name"] == "Milk"
    assert grocery["quantity"] == "2 cartons"

    patched = client.patch(f"/api/groceries/{grocery['id']}", json={"completed": True})
    assert patched.status_code == 200
    assert patched.get_json()["completed"] is True

    deleted = client.delete(f"/api/groceries/{grocery['id']}")
    assert deleted.status_code == 204
    assert client.get("/api/groceries").get_json()["groceries"] == []


def test_grocery_validation(client):
    assert client.post("/api/groceries", json={"name": "   "}).status_code == 400
    assert client.post("/api/groceries", json={"name": "Rice", "quantity": "x" * 51}).status_code == 400
