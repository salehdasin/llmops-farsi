"""Tests for schema validation"""
import pytest
from pydantic import ValidationError
from src.schemas.log import LLMLogCreate, Environment, LogStatus


def test_minimal_valid_log():
    """Test creating a log with minimal required fields"""
    log = LLMLogCreate(
        app_name="test-app",
        environment=Environment.DEV,
        model_name="gpt-4",
        provider_name="openai",
        latency_ms=100,
        status=LogStatus.SUCCESS,
    )
    assert log.app_name == "test-app"
    assert log.environment == Environment.DEV
    assert log.latency_ms == 100


def test_full_log_with_all_fields():
    """Test creating a log with all optional fields"""
    log = LLMLogCreate(
        app_name="test-app",
        environment=Environment.PRODUCTION,
        app_version="v1.0.0",
        user_id="user123",
        session_id="sess456",
        request_role="user",
        request_content_preview="Test question",
        response_content_preview="Test answer",
        input_tokens=100,
        output_tokens=200,
        model_name="gpt-4-turbo",
        provider_name="openai",
        temperature=0.7,
        max_tokens=2000,
        latency_ms=1500,
        estimated_cost_usd=0.001,
        status=LogStatus.SUCCESS,
        tags=["test", "demo"],
        meta={"key": "value"},
    )
    assert log.input_tokens == 100
    assert log.output_tokens == 200
    assert log.temperature == 0.7
    assert len(log.tags) == 2


def test_invalid_environment():
    """Test that invalid environment is rejected"""
    with pytest.raises(ValidationError):
        LLMLogCreate(
            app_name="test-app",
            environment="invalid",  # type: ignore
            model_name="gpt-4",
            provider_name="openai",
            latency_ms=100,
            status=LogStatus.SUCCESS,
        )


def test_invalid_status():
    """Test that invalid status is rejected"""
    with pytest.raises(ValidationError):
        LLMLogCreate(
            app_name="test-app",
            environment=Environment.DEV,
            model_name="gpt-4",
            provider_name="openai",
            latency_ms=100,
            status="invalid",  # type: ignore
        )


def test_negative_latency():
    """Test that negative latency is rejected"""
    with pytest.raises(ValidationError):
        LLMLogCreate(
            app_name="test-app",
            environment=Environment.DEV,
            model_name="gpt-4",
            provider_name="openai",
            latency_ms=-100,
            status=LogStatus.SUCCESS,
        )


def test_negative_tokens():
    """Test that negative tokens are rejected"""
    with pytest.raises(ValidationError):
        LLMLogCreate(
            app_name="test-app",
            environment=Environment.DEV,
            model_name="gpt-4",
            provider_name="openai",
            latency_ms=100,
            status=LogStatus.SUCCESS,
            input_tokens=-10,
        )


def test_invalid_temperature():
    """Test that temperature outside 0-2 range is rejected"""
    with pytest.raises(ValidationError):
        LLMLogCreate(
            app_name="test-app",
            environment=Environment.DEV,
            model_name="gpt-4",
            provider_name="openai",
            latency_ms=100,
            status=LogStatus.SUCCESS,
            temperature=3.0,
        )


def test_tags_empty_strings_removed():
    """Test that empty strings are removed from tags"""
    log = LLMLogCreate(
        app_name="test-app",
        environment=Environment.DEV,
        model_name="gpt-4",
        provider_name="openai",
        latency_ms=100,
        status=LogStatus.SUCCESS,
        tags=["valid", "", "  ", "another"],
    )
    assert log.tags == ["valid", "another"]
