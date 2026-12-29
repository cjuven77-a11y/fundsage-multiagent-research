"""Tests for the unified tool registry (timeout / retry / truncation)."""

import time

import pytest
from langchain_core.tools import tool

from tradingagents.graph.tool_registry import ToolRegistry, _truncate


def test_truncate_short_string_unchanged():
    assert _truncate("abc", 100) == "abc"


def test_truncate_long_string_cut():
    out = _truncate("x" * 100, 10)
    assert out.startswith("x" * 10)
    assert len(out) < 100


def test_truncate_none_limit_keeps_result():
    assert _truncate("x" * 1000, None) == "x" * 1000


def test_truncate_non_string_result():
    result = ["x"] * 1000  # str() length > limit
    out = _truncate(result, 10)
    assert isinstance(out, str) and len(out) < 1000


def test_retry_then_succeed():
    calls = {"n": 0}

    @tool
    def flaky() -> str:
        """Fail twice then succeed."""
        calls["n"] += 1
        if calls["n"] < 3:
            raise ValueError("transient")
        return "ok"

    registry = ToolRegistry(max_retries=2)
    registry.register(flaky)
    assert registry.get("flaky").func() == "ok"
    assert calls["n"] == 3


def test_retry_exhausted_raises():
    @tool
    def always_fails() -> str:
        """Always raise."""
        raise RuntimeError("boom")

    registry = ToolRegistry(max_retries=1)
    registry.register(always_fails)
    with pytest.raises(RuntimeError):
        registry.get("always_fails").func()


def test_timeout_raises():
    @tool
    def slow() -> str:
        """Sleep then return."""
        time.sleep(0.4)
        return "done"

    registry = ToolRegistry(timeout_seconds=0.1, max_retries=0)
    registry.register(slow)
    with pytest.raises(TimeoutError):
        registry.get("slow").func()


def test_result_truncated_after_call():
    @tool
    def big() -> str:
        """Return a long string."""
        return "y" * 1000

    registry = ToolRegistry(max_result_chars=20)
    registry.register(big)
    out = registry.get("big").func()
    assert len(out) < 1000
    assert out.startswith("y" * 20)


def test_tool_node_builds_from_names():
    @tool
    def alpha() -> str:
        """Return a."""
        return "a"

    @tool
    def beta() -> str:
        """Return b."""
        return "b"

    registry = ToolRegistry()
    registry.register_many([alpha, beta])
    node = registry.tool_node(["alpha", "beta"])
    assert node is not None
    assert set(registry.tool_names) == {"alpha", "beta"}


def test_per_tool_override():
    @tool
    def no_timeout() -> str:
        """Return fast."""
        return "fast"

    registry = ToolRegistry(timeout_seconds=0.05)
    registry.register(no_timeout, timeout=None)  # override: no timeout
    assert registry.get("no_timeout").func() == "fast"
