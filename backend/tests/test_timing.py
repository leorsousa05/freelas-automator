import logging

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.middleware.timing import TimingMiddleware
from app.utils.timing import timed


def test_timed_sync_logs_start_and_end(caplog):
    caplog.set_level(logging.INFO)

    @timed()
    def slow_add(a, b):
        return a + b

    result = slow_add(2, 3)
    assert result == 5

    assert "[TIMER] START slow_add" in caplog.text
    assert "[TIMER] END slow_add" in caplog.text


@pytest.mark.asyncio
async def test_timed_async_logs_start_and_end(caplog):
    caplog.set_level(logging.INFO)

    @timed()
    async def slow_multiply(a, b):
        return a * b

    result = await slow_multiply(3, 4)
    assert result == 12

    assert "[TIMER] START slow_multiply" in caplog.text
    assert "[TIMER] END slow_multiply" in caplog.text


def test_timed_include_args(caplog):
    caplog.set_level(logging.INFO)

    @timed(include_args=["category"])
    def fetch(category, secret):
        return category

    fetch("dev", "password123")

    assert "[TIMER] START fetch(category=dev)" in caplog.text
    assert "password123" not in caplog.text


def test_timed_logs_end_on_exception(caplog):
    caplog.set_level(logging.INFO)

    @timed()
    def fail():
        raise ValueError("boom")

    with pytest.raises(ValueError, match="boom"):
        fail()

    assert "[TIMER] START fail" in caplog.text
    assert "[TIMER] END fail" in caplog.text


def test_timing_middleware_logs_request(caplog):
    caplog.set_level(logging.INFO)

    app = FastAPI()
    app.add_middleware(TimingMiddleware)

    @app.get("/test")
    def endpoint():
        return {"ok": True}

    client = TestClient(app)
    response = client.get("/test")
    assert response.status_code == 200

    assert "[REQ] START GET /test" in caplog.text
    assert "[REQ] END GET /test 200" in caplog.text


def test_timing_middleware_logs_end_on_exception(caplog):
    caplog.set_level(logging.INFO)

    app = FastAPI()
    app.add_middleware(TimingMiddleware)

    @app.get("/error")
    def endpoint():
        raise ValueError("boom")

    client = TestClient(app, raise_server_exceptions=False)
    response = client.get("/error")
    assert response.status_code == 500

    assert "[REQ] START GET /error" in caplog.text
    assert "[REQ] END GET /error 500" in caplog.text
