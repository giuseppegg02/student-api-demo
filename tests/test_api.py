from fastapi.testclient import TestClient

from app.main import app, get_gemini_client


class FakeGeminiClient:
    model_name = "fake-gemini"

    def ask(self, question: str) -> str:  # pragma: no cover - simple stub
        return f"Risposta simulata a: {question}"


client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    payload = response.json()
    assert "what_is_an_api" in payload


def test_list_items_returns_seed_data():
    response = client.get("/items")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 2


def test_create_and_get_item():
    new_item = {"name": "Penna 3D", "description": "Per prototipi"}
    create_response = client.post("/items", json=new_item)
    assert create_response.status_code == 201
    created = create_response.json()

    get_response = client.get(f"/items/{created['id']}")
    assert get_response.status_code == 200
    assert get_response.json()["name"] == "Penna 3D"


def test_update_and_delete_item():
    new_item = {"name": "Tablet", "description": "Per disegnare"}
    create_response = client.post("/items", json=new_item)
    item_id = create_response.json()["id"]

    update_payload = {"description": "Per disegnare e prendere appunti"}
    update_response = client.put(f"/items/{item_id}", json=update_payload)
    assert update_response.status_code == 200
    assert update_response.json()["description"].endswith("appunti")

    delete_response = client.delete(f"/items/{item_id}")
    assert delete_response.status_code == 204

    missing_response = client.get(f"/items/{item_id}")
    assert missing_response.status_code == 404


def test_ai_answer_endpoint_uses_override():
    app.dependency_overrides[get_gemini_client] = lambda: FakeGeminiClient()
    try:
        response = client.get("/ai/answer", params={"question": "Cos'è un'API?"})
        assert response.status_code == 200
        payload = response.json()
        assert payload["model"] == FakeGeminiClient.model_name
        assert "API" in payload["answer"]
    finally:
        app.dependency_overrides.pop(get_gemini_client, None)
