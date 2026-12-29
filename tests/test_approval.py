"""Tests for the human-approval gate (阶段2 人工审批)."""

from typing import TypedDict

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command

from tradingagents.graph.approval import _to_verdict, create_approval_node


def test_to_verdict_approve_string():
    assert _to_verdict("approve") == (True, "")
    assert _to_verdict("yes") == (True, "")
    assert _to_verdict("发布") == (True, "")


def test_to_verdict_reject_string():
    assert _to_verdict("reject") == (False, "reject")


def test_to_verdict_dict():
    assert _to_verdict({"approved": True, "comment": "ok"}) == (True, "ok")
    assert _to_verdict({"approved": False}) == (False, "")


class _S(TypedDict):
    final_trade_decision: str
    approval_status: str
    approval_comment: str
    approval_time: str


def _build_app():
    g = StateGraph(_S)
    g.add_node("approval", create_approval_node())
    g.add_edge(START, "approval")
    g.add_edge("approval", END)
    return g.compile(checkpointer=MemorySaver())


def test_approval_node_pauses_then_approves():
    app = _build_app()
    cfg = {"configurable": {"thread_id": "t-approve"}}

    r1 = app.invoke({"final_trade_decision": "Rating: Hold"}, cfg)
    assert "__interrupt__" in r1  # run paused for human approval

    r2 = app.invoke(Command(resume="approve"), cfg)
    assert r2["approval_status"] == "approved"


def test_approval_node_pauses_then_rejects():
    app = _build_app()
    cfg = {"configurable": {"thread_id": "t-reject"}}

    r1 = app.invoke({"final_trade_decision": "Rating: Buy"}, cfg)
    assert "__interrupt__" in r1

    r2 = app.invoke(Command(resume="reject"), cfg)
    assert r2["approval_status"] == "rejected"


def test_approval_node_dict_payload_with_comment():
    app = _build_app()
    cfg = {"configurable": {"thread_id": "t-dict"}}

    app.invoke({"final_trade_decision": "Rating: Hold"}, cfg)
    r2 = app.invoke(Command(resume={"approved": True, "comment": "数据核对通过"}), cfg)
    assert r2["approval_status"] == "approved"
    assert r2["approval_comment"] == "数据核对通过"
