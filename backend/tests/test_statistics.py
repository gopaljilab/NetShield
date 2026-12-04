"""Tests for Telemetry and Operational Statistics Endpoint."""

from typing import Dict, Any
import pytest
from fastapi.testclient import TestClient


def test_statistics_initial_state(client: TestClient):
    """Verify statistics counters start at zero."""
    response = client.get("/api/v1/statistics")
    assert response.status_code == 200

    data = response.json()
    assert data["total_predictions"] == 0
    assert data["normal_predictions"] == 0
    assert data["attack_predictions"] == 0
    assert data["predictions_by_model"] == {}
    assert data["uptime_seconds"] >= 0.0
    assert "In-memory counters reset" in data["ephemeral_notice"]


def test_statistics_increments_after_predictions(
    client: TestClient,
    sample_normal_flow: Dict[str, Any],
    sample_attack_flow: Dict[str, Any]
):
    """Verify statistics counters accurately track predictions and breakdown by model."""
    # 1. Single normal flow with XGBoost
    client.post("/api/v1/predict", json=sample_normal_flow)

    # 2. Single attack flow with Random Forest
    client.post("/api/v1/predict?model_name=random_forest", json=sample_attack_flow)

    # 3. Batch of 2 flows with XGBoost
    batch = {"flows": [sample_normal_flow, sample_attack_flow], "model_name": "xgboost"}
    client.post("/api/v1/predict/batch", json=batch)

    # Check cumulative statistics
    response = client.get("/api/v1/statistics")
    assert response.status_code == 200

    data = response.json()
    assert data["total_predictions"] == 4
    assert data["normal_predictions"] == 2
    assert data["attack_predictions"] == 2
    assert data["predictions_by_model"]["xgboost"] == 3
    assert data["predictions_by_model"]["random_forest"] == 1


def test_recent_predictions_sync_and_source_normalization(
    client: TestClient,
    sample_normal_flow: Dict[str, Any],
    sample_attack_flow: Dict[str, Any],
):
    """Verify /api/v1/predictions/recent returns newest-first records with safe source tags."""
    r1 = client.post("/api/v1/predict?source=live_capture", json=sample_normal_flow)
    r2 = client.post("/api/v1/predict?source=untrusted_tag", json=sample_attack_flow)
    assert r1.status_code == 200 and r2.status_code == 200
    id1 = r1.json()["prediction_id"]
    id2 = r2.json()["prediction_id"]
    assert id1 and id2 and id1 != id2

    recent = client.get("/api/v1/predictions/recent?limit=10").json()
    assert recent["total_available"] == 2
    # Newest first
    assert recent["predictions"][0]["id"] == id2
    assert recent["predictions"][0]["source"] == "api"
    assert recent["predictions"][1]["id"] == id1
    assert recent["predictions"][1]["source"] == "live_capture"
