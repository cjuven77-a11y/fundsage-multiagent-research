"""Debate round controller: max-round cap + convergence detection.

The upstream debate loop stops on a hardcoded ``count >= 2 * max_rounds`` — it
always runs the full budget even when the two sides have already agreed. This
module replaces that with an explicit, Pydantic-typed *orchestration state* and
a ``RoundController`` that stops early on convergence:

* **max_rounds**       — the hard upper bound (unchanged behaviour when no signal)
* **convergence**      — stop once the consensus rating is stable for
  ``convergence_window`` rounds in a row ("连续两轮评级不变即停")

The consensus rating of a round is the *shared* 5-tier rating (Buy…Sell) when
the bull and bear sides independently reach the same call; disagreement yields
``None`` and never triggers convergence (a Buy-vs-Sell standoff is real
disagreement, not a converged verdict).

This is intentionally a pure module: it takes rating strings in and returns a
boolean, so it is unit-testable without any LLM or network.
"""

from __future__ import annotations

from pydantic import BaseModel, Field

from tradingagents.agents.utils.rating import consensus_rating as _consensus_rating


class DebateRound(BaseModel):
    """One full debate round (one bull turn + one bear turn)."""

    round_index: int
    bull_rating: str | None = Field(default=None, description="Bull 侧立场评级")
    bear_rating: str | None = Field(default=None, description="Bear 侧立场评级")
    consensus: str | None = Field(
        default=None, description="双方一致时的共识评级；分歧时为 None"
    )


class ConvergenceState(BaseModel):
    """Pydantic-typed orchestration state for debate round control.

    This is the "state schema" for the re-written orchestration layer: instead of
    the upstream loose ``dict`` counters, round progress and convergence are
    explicit, typed fields.
    """

    max_rounds: int = 1
    convergence_window: int = 2
    ratings_history: list[str] = Field(
        default_factory=list, description="每轮共识评级序列（None 表示分歧）"
    )
    rounds: list[DebateRound] = Field(default_factory=list)
    converged: bool = False
    converged_at_round: int | None = None

    def record(self, round_index: int, bull_rating: str | None, bear_rating: str | None) -> None:
        """Append one round and recompute convergence."""
        consensus = (
            bull_rating if (bull_rating is not None and bull_rating == bear_rating) else None
        )
        self.rounds.append(
            DebateRound(
                round_index=round_index,
                bull_rating=bull_rating,
                bear_rating=bear_rating,
                consensus=consensus,
            )
        )
        self.ratings_history.append(consensus)


class RoundController:
    """Decides whether a debate should stop: cap hit, or rating converged."""

    def __init__(self, max_rounds: int = 1, convergence_window: int = 2):
        if max_rounds < 1:
            raise ValueError("max_rounds must be >= 1")
        if convergence_window < 2:
            raise ValueError("convergence_window must be >= 2")
        self.max_rounds = max_rounds
        self.convergence_window = convergence_window

    def should_stop(self, ratings_history: list[str]) -> bool:
        """Return True when the debate should end.

        * cap: completed rounds >= max_rounds
        * convergence: the last ``convergence_window`` consensus ratings are
          identical and non-None ("连续 N 轮评级不变即停")
        """
        if len(ratings_history) >= self.max_rounds:
            return True
        return self._converged(ratings_history)

    def _converged(self, ratings_history: list[str]) -> bool:
        if len(ratings_history) < self.convergence_window:
            return False
        recent = ratings_history[-self.convergence_window :]
        return all(r is not None for r in recent) and len(set(recent)) == 1

    @staticmethod
    def consensus_rating(bull_text: str, bear_text: str) -> str | None:
        """Extract the consensus 5-tier rating from both sides' turns.

        Returns the shared rating when both sides independently reach the same
        call, else ``None`` (disagreement / no extractable rating).
        """
        return _consensus_rating(bull_text, bear_text)
