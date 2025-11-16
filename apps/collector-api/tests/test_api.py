"""Basic tests for the Collector API"""
import pytest
from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)


def test_root_endpoint():
    """Test root endpoint returns health status"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["service"] == "LLMOps Farsi Collector API"
    assert data["status"] == "healthy"


def test_health_endpoint():
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_create_log_without_api_key():
    """Test that log creation requires API key"""
    response = client.post(
        "/v1/logs",
        json={
            "logs": [
                {
                    "app_name": "test-app",
                    "environment": "dev",
                    "model_name": "gpt-4",
                    "provider_name": "openai",
                    "latency_ms": 100,
                    "status": "success",
                }
            ]
        },
    )
    assert response.status_code == 401


def test_create_log_with_invalid_api_key():
    """Test that invalid API key is rejected"""
    response = client.post(
        "/v1/logs",
        headers={"X-API-Key": "invalid-key"},
        json={
            "logs": [
                {
                    "app_name": "test-app",
                    "environment": "dev",
                    "model_name": "gpt-4",
                    "provider_name": "openai",
                    "latency_ms": 100,
                    "status": "success",
                }
            ]
        },
    )
    assert response.status_code == 403


def test_create_log_with_valid_data():
    """Test log creation with valid data"""
    response = client.post(
        "/v1/logs",
        headers={"X-API-Key": "dev-key-12345"},
        json={
            "logs": [
                {
                    "app_name": "test-app",
                    "environment": "dev",
                    "model_name": "gpt-4-turbo",
                    "provider_name": "openai",
                    "latency_ms": 1500,
                    "status": "success",
                    "input_tokens": 100,
                    "output_tokens": 200,
                    "estimated_cost_usd": 0.001,
                    "tags": ["test"],
                }
            ]
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["created"] == 1
    assert len(data["ids"]) == 1


def test_list_logs_requires_api_key():
    """Test that listing logs requires API key"""
    response = client.get("/v1/logs")
    assert response.status_code == 401


def test_list_logs_with_api_key():
    """Test listing logs with API key"""
    response = client.get("/v1/logs", headers={"X-API-Key": "dev-key-12345"})
    assert response.status_code == 200
    data = response.json()
    assert "logs" in data
    assert "total" in data
    assert "page" in data


def test_metrics_overview_requires_api_key():
    """Test that metrics overview requires API key"""
    response = client.get("/v1/metrics/overview")
    assert response.status_code == 401


def test_metrics_overview_with_api_key():
    """Test metrics overview with API key"""
    response = client.get("/v1/metrics/overview", headers={"X-API-Key": "dev-key-12345"})
    assert response.status_code == 200
    data = response.json()
    assert "total_requests" in data
    assert "success_rate" in data
    assert "avg_latency_ms" in data


def test_app_metrics_requires_api_key():
    """Test that app metrics require API key"""
    response = client.get("/v1/metrics/apps")
    assert response.status_code == 401


def test_app_metrics_with_api_key():
    """Test app metrics with API key"""
    response = client.get("/v1/metrics/apps", headers={"X-API-Key": "dev-key-12345"})
    assert response.status_code == 200
    data = response.json()
    assert "apps" in data
    assert "total_apps" in data
