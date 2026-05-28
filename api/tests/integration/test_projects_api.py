from fastapi.testclient import TestClient


def test_create_project_returns_201_and_body(client: TestClient):
    response = client.post("/api/v1/projects", json={"name": "Demo", "description": "x"})
    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "Demo"
    assert "id" in body


def test_get_unknown_project_returns_404(client: TestClient):
    response = client.get("/api/v1/projects/00000000-0000-0000-0000-000000000000")
    assert response.status_code == 404


def test_list_projects_returns_200_and_array(client: TestClient):
    response = client.get("/api/v1/projects")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_create_project_with_invalid_payload_returns_422(client: TestClient):
    response = client.post("/api/v1/projects", json={"name": ""})  # too short
    assert response.status_code == 422
