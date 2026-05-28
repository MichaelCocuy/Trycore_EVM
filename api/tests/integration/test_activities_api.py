from fastapi.testclient import TestClient


def _create_project(client: TestClient) -> str:
    return client.post("/api/v1/projects", json={"name": "P", "description": None}).json()["id"]


def test_create_activity_returns_201_with_evm(client: TestClient):
    project_id = _create_project(client)
    response = client.post(
        f"/api/v1/projects/{project_id}/activities",
        json={
            "name": "A1",
            "bac": "1000",
            "planned_percent": "0.5",
            "actual_percent": "0.4",
            "actual_cost": "500",
        },
    )
    assert response.status_code == 201
    body = response.json()
    # Numeric comparisons: Decimal serialization may produce strings like "500.00" or floats
    # depending on Pydantic config. Compare numerically.
    assert float(body["evm"]["pv"]) == 500.0
    assert float(body["evm"]["ev"]) == 400.0
    assert float(body["evm"]["cpi"]) == 0.8
    assert body["evm"]["cost_status"] == "OVER_BUDGET"


def test_create_activity_for_missing_project_returns_404(client: TestClient):
    response = client.post(
        "/api/v1/projects/00000000-0000-0000-0000-000000000000/activities",
        json={
            "name": "A",
            "bac": "1",
            "planned_percent": "0",
            "actual_percent": "0",
            "actual_cost": "0",
        },
    )
    assert response.status_code == 404


def test_create_activity_with_invalid_percent_returns_422(client: TestClient):
    project_id = _create_project(client)
    response = client.post(
        f"/api/v1/projects/{project_id}/activities",
        json={
            "name": "A",
            "bac": "1",
            "planned_percent": "1.5",
            "actual_percent": "0",
            "actual_cost": "0",
        },
    )
    assert response.status_code == 422


def test_list_activities_returns_200(client: TestClient):
    project_id = _create_project(client)
    response = client.get(f"/api/v1/projects/{project_id}/activities")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_update_activity_returns_200(client: TestClient):
    project_id = _create_project(client)
    activity_id = client.post(
        f"/api/v1/projects/{project_id}/activities",
        json={
            "name": "A",
            "bac": "1000",
            "planned_percent": "0.5",
            "actual_percent": "0.5",
            "actual_cost": "500",
        },
    ).json()["id"]

    response = client.patch(
        f"/api/v1/activities/{activity_id}",
        json={"actual_percent": "0.6"},
    )
    assert response.status_code == 200
    assert float(response.json()["actual_percent"]) == 0.6


def test_update_unknown_activity_returns_404(client: TestClient):
    response = client.patch(
        "/api/v1/activities/00000000-0000-0000-0000-000000000000",
        json={"name": "x"},
    )
    assert response.status_code == 404


def test_delete_activity_returns_204(client: TestClient):
    project_id = _create_project(client)
    activity_id = client.post(
        f"/api/v1/projects/{project_id}/activities",
        json={
            "name": "A",
            "bac": "1",
            "planned_percent": "0",
            "actual_percent": "0",
            "actual_cost": "0",
        },
    ).json()["id"]

    response = client.delete(f"/api/v1/activities/{activity_id}")
    assert response.status_code == 204


def test_delete_unknown_activity_returns_404(client: TestClient):
    response = client.delete("/api/v1/activities/00000000-0000-0000-0000-000000000000")
    assert response.status_code == 404
