"""Integration tests for the Postgres checkpoint backend.

These need a live Postgres; set ``TRADINGAGENTS_TEST_POSTGRES_URI`` to run them
(e.g. ``docker compose up -d postgres`` then
``export TRADINGAGENTS_TEST_POSTGRES_URI=postgresql://tradingagents:tradingagents@127.0.0.1:5434/tradingagents``).
Without the variable they are skipped, so the default unit run stays offline.
"""

import os
from typing import TypedDict

import pytest
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

from tradingagents.graph.checkpointer import (
    checkpoint_step,
    clear_checkpoint,
    get_checkpointer,
    has_checkpoint,
    thread_id,
)

URI = os.environ.get("TRADINGAGENTS_TEST_POSTGRES_URI")

pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(not URI, reason="TRADINGAGENTS_TEST_POSTGRES_URI not set"),
]


class _S(TypedDict):
    x: int


def _step1(state: _S) -> dict:
    return {"x": state["x"] + 10}


def _step2(state: _S) -> dict:
    val = interrupt({"message": "continue?"})
    return {"x": state["x"] + val}


def _build_graph():
    g = StateGraph(_S)
    g.add_node("step1", _step1)
    g.add_node("step2", _step2)
    g.add_edge(START, "step1")
    g.add_edge("step1", "step2")
    g.add_edge("step2", END)
    return g


def test_postgres_checkpoint_roundtrip():
    ticker, date = "510300", "2026-12-29"
    tid = thread_id(ticker, date, "roundtrip")
    with get_checkpointer("fund_data", ticker, URI) as saver:
        app = _build_graph().compile(checkpointer=saver)
        app.invoke({"x": 0}, {"configurable": {"thread_id": tid}})

    assert has_checkpoint("fund_data", ticker, date, "roundtrip", URI)
    assert checkpoint_step("fund_data", ticker, date, "roundtrip", URI) is not None

    clear_checkpoint("fund_data", ticker, date, "roundtrip", URI)
    assert not has_checkpoint("fund_data", ticker, date, "roundtrip", URI)


def test_postgres_resume_after_interrupt():
    ticker, date = "159915", "2026-12-29"
    tid = thread_id(ticker, date, "resume")
    cfg = {"configurable": {"thread_id": tid}}

    with get_checkpointer("fund_data", ticker, URI) as saver:
        app = _build_graph().compile(checkpointer=saver)
        r1 = app.invoke({"x": 0}, cfg)
        assert r1["x"] == 10  # interrupted at step2

    # A fresh saver (new process) resumes the same thread from the checkpoint.
    with get_checkpointer("fund_data", ticker, URI) as saver2:
        app2 = _build_graph().compile(checkpointer=saver2)
        r2 = app2.invoke(Command(resume=5), cfg)
        assert r2["x"] == 15

    clear_checkpoint("fund_data", ticker, date, "resume", URI)
