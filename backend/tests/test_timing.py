import logging

import pytest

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
