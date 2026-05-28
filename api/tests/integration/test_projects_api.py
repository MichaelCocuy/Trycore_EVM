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


def test_get_project_happy_path_returns_evm(client: TestClient):
    create_resp = client.post("/api/v1/projects", json={"name": "P1", "description": None})
    project_id = create_resp.json()["id"]

    response = client.get(f"/api/v1/projects/{project_id}")
    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "P1"
    assert "evm" in body
    assert body["activity_count"] == 0


def test_update_project_returns_200(client: TestClient):
    project_id = client.post("/api/v1/projects", json={"name": "Old", "description": None}).json()[
        "id"
    ]
    response = client.patch(f"/api/v1/projects/{project_id}", json={"name": "New"})
    assert response.status_code == 200
    assert response.json()["name"] == "New"


def test_update_unknown_project_returns_404(client: TestClient):
    response = client.patch(
        "/api/v1/projects/00000000-0000-0000-0000-000000000000",
        json={"name": "x"},
    )
    assert response.status_code == 404


def test_delete_project_returns_204(client: TestClient):
    project_id = client.post("/api/v1/projects", json={"name": "X", "description": None}).json()[
        "id"
    ]
    response = client.delete(f"/api/v1/projects/{project_id}")
    assert response.status_code == 204


def test_delete_unknown_project_returns_404(client: TestClient):
    response = client.delete("/api/v1/projects/00000000-0000-0000-0000-000000000000")
    assert response.status_code == 404
