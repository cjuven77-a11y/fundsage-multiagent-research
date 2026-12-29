"""Human-approval gate before a fund research report is published.

The approval node sits after the Portfolio Manager and before the graph's END.
It uses LangGraph ``interrupt`` to *pause* the run and ask a human whether to
publish, then records the verdict into the state so the report/audit log can
trace "谁在何时基于什么数据做了什么审批".

The resume payload is either a plain string ("approve"/"reject") or a dict
``{"approved": bool, "comment": str}``; both are accepted so callers (CLI, API,
tests) can drive it with the shape that suits them.
"""

from __future__ import annotations

from datetime import datetime

from langgraph.types import interrupt

from tradingagents.agents.utils.rating import extract_rating

# Approving verbs/words accepted as an approval (case-insensitive).
_APPROVE_TOKENS = {"approve", "approved", "yes", "y", "ok", "okay", "1", "true", "发布", "通过"}


def _to_verdict(payload) -> tuple[bool, str]:
    if isinstance(payload, dict):
        return bool(payload.get("approved", False)), str(payload.get("comment", "") or "")
    text = str(payload).strip().lower()
    approved = text in _APPROVE_TOKENS
    return approved, str(payload) if not approved else ""


def create_approval_node():
    """Build the approval node (an ``interrupt``-gated publish gate)."""

    def approval_node(state: dict) -> dict:
        final_decision = state.get("final_trade_decision", "")
        rating = extract_rating(final_decision) or "REVIEW"

        payload = interrupt(
            {
                "type": "approval",
                "message": "投研报告已生成，是否发布？（approve / reject）",
                "rating": rating,
                "decision_excerpt": final_decision[:300],
            }
        )

        approved, comment = _to_verdict(payload)
        return {
            "approval_status": "approved" if approved else "rejected",
            "approval_comment": comment,
            "approval_time": datetime.now().isoformat(timespec="seconds"),
        }

    return approval_node
