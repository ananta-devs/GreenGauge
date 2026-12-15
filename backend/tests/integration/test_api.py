"""Integration tests for the GreenGauge FastAPI API."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from greengauge.main import app
from greengauge.storage.database import Base, get_db
from greengauge.storage import models  # Ensures all models are registered with Base.metadata

# In-memory test SQLite DB with StaticPool so all connections share the same memory instance
TEST_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(scope="module", autouse=True)
def setup_test_db():
    Base.metadata.create_all(bind=engine)
    app.dependency_overrides[get_db] = override_get_db
    yield
    Base.metadata.drop_all(bind=engine)
    app.dependency_overrides.clear()


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def test_health_check(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "version" in data
    assert data["service"] == "GreenGauge"


def test_hardware_endpoint(client):
    response = client.get("/api/hardware")
    assert response.status_code == 200
    data = response.json()
    assert "cpu" in data
    assert "ram" in data
    assert "gpus" in data
    assert "energy_interfaces" in data


def test_processes_endpoint(client):
    response = client.get("/api/processes")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0
    # Spot-check fields
    proc = data[0]
    assert "pid" in proc
    assert "name" in proc


def test_task_crud_lifecycle(client):
    # 1. Create task
    payload = {
        "name": "Integration Test Task",
        "category": "Testing",
        "description": "Task created for automated API test",
        "project_name": "GreenGauge",
    }
    create_res = client.post("/api/tasks", json=payload)
    assert create_res.status_code == 201
    task_data = create_res.json()
    task_id = task_data["id"]
    assert task_data["name"] == payload["name"]
    assert task_data["category"] == payload["category"]

    # 2. Get task by ID
    get_res = client.get(f"/api/tasks/{task_id}")
    assert get_res.status_code == 200
    assert get_res.json()["id"] == task_id

    # 3. List tasks
    list_res = client.get("/api/tasks")
    assert list_res.status_code == 200
    tasks = list_res.json()
    assert any(t["id"] == task_id for t in tasks)


def test_session_lifecycle(client):
    import os

    # Create task first
    task_res = client.post(
        "/api/tasks",
        json={
            "name": "Session Lifecycle Task",
            "category": "Coding",
            "description": "Testing full session start/status/stop",
        },
    )
    task_id = task_res.json()["id"]

    # Current session when idle
    current_res = client.get("/api/sessions/current")
    assert current_res.status_code == 200
    assert current_res.json()["status"] == "idle"

    # Start session tracking current test process
    current_pid = os.getpid()
    start_payload = {
        "root_pids": [current_pid],
        "include_children": True,
        "measurement_engine": "codecarbon",
        "carbon_region": "GLOBAL",
    }
    start_res = client.post(f"/api/tasks/{task_id}/sessions/start", json=start_payload)
    assert start_res.status_code == 201
    start_data = start_res.json()
    session_id = start_data["session_id"]
    assert start_data["task_id"] == task_id

    # Verify current session is active
    active_res = client.get("/api/sessions/current")
    assert active_res.status_code == 200
    assert active_res.json()["status"] == "running"
    assert active_res.json()["session_id"] == session_id

    # Live status check
    import time
    time.sleep(1.0)
    live_res = client.get(f"/api/sessions/{session_id}/live")
    assert live_res.status_code == 200
    live_data = live_res.json()
    assert live_data["status"] == "running"
    assert live_data["active_process_count"] >= 1

    # Stop session
    stop_res = client.post(f"/api/sessions/{session_id}/stop")
    assert stop_res.status_code == 200
    stop_data = stop_res.json()
    assert stop_data["session_id"] == session_id
    assert stop_data["status"] in ("completed", "stopped")
    assert "duration_seconds" in stop_data

    # Report check
    report_res = client.get(f"/api/sessions/{session_id}/report")
    assert report_res.status_code == 200
    report_data = report_res.json()
    assert report_data["session_id"] == session_id
    assert "attribution" in report_data

    # Export endpoints
    for fmt in ("json", "csv", "markdown"):
        export_res = client.get(f"/api/sessions/{session_id}/export?format={fmt}")
        assert export_res.status_code == 200
        assert len(export_res.text) > 0


def test_analytics_endpoints(client):
    # Summary
    summary_res = client.get("/api/analytics/summary")
    assert summary_res.status_code == 200
    data = summary_res.json()
    assert "total_sessions" in data
    assert "completed_sessions" in data
    assert "total_attributed_energy_kwh" in data

    # Compare endpoint (requires at least 2 IDs)
    compare_res = client.post("/api/analytics/compare", json={"session_ids": ["dummy-session-1", "dummy-session-2"]})
    assert compare_res.status_code == 200
    c_data = compare_res.json()
    assert "sessions" in c_data
