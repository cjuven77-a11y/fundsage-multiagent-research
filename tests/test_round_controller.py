"""Tests for the debate round controller (max cap + convergence)."""

import pytest

from tradingagents.graph.round_controller import (
    ConvergenceState,
    RoundController,
)


def test_stops_at_cap():
    ctrl = RoundController(max_rounds=2, convergence_window=2)
    # Two completed rounds with no convergence -> cap forces stop
    assert ctrl.should_stop(["Hold", "Buy"]) is True


def test_does_not_stop_before_cap_without_convergence():
    ctrl = RoundController(max_rounds=3, convergence_window=2)
    assert ctrl.should_stop(["Buy"]) is False
    assert ctrl.should_stop(["Buy", "Hold"]) is False


def test_converges_when_rating_stable():
    ctrl = RoundController(max_rounds=5, convergence_window=2)
    # Two consecutive identical ratings -> early stop, before the cap
    assert ctrl.should_stop(["Hold", "Hold"]) is True


def test_convergence_ignores_none_disagreement():
    ctrl = RoundController(max_rounds=5, convergence_window=2)
    # None = the two sides disagreed; must NOT count as convergence
    assert ctrl.should_stop([None, None]) is False


def test_convergence_needs_full_window():
    ctrl = RoundController(max_rounds=5, convergence_window=3)
    assert ctrl.should_stop(["Buy", "Buy"]) is False  # only 2 < 3
    assert ctrl.should_stop(["Buy", "Buy", "Buy"]) is True


def test_convergence_requires_same_rating():
    ctrl = RoundController(max_rounds=5, convergence_window=2)
    assert ctrl.should_stop(["Buy", "Sell"]) is False


def test_consensus_rating_agreement():
    assert RoundController.consensus_rating("Rating: Hold", "Rating: Hold") == "Hold"


def test_consensus_rating_disagreement():
    assert RoundController.consensus_rating("Rating: Buy", "Rating: Sell") is None


def test_consensus_rating_unparseable():
    assert RoundController.consensus_rating("no rating here", "also nothing") is None


def test_consensus_rating_partial_is_none():
    # One side has a rating, the other does not -> not a consensus
    assert RoundController.consensus_rating("Rating: Buy", "no rating") is None


def test_invalid_max_rounds():
    with pytest.raises(ValueError):
        RoundController(max_rounds=0)


def test_invalid_convergence_window():
    with pytest.raises(ValueError):
        RoundController(convergence_window=1)


def test_convergence_state_records_and_flags():
    st = ConvergenceState(max_rounds=5, convergence_window=2)
    st.record(1, "Hold", "Hold")
    assert st.ratings_history == ["Hold"]
    assert st.converged is False
    st.record(2, "Hold", "Hold")
    assert st.ratings_history == ["Hold", "Hold"]
    assert st.converged is False  # convergence is evaluated by the controller, not the record


def test_convergence_state_disagreement_records_none():
    st = ConvergenceState(convergence_window=2)
    st.record(1, "Buy", "Sell")
    assert st.ratings_history == [None]
    assert st.rounds[0].consensus is None
