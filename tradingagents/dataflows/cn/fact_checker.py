"""Number-level fact checking for fund research reports (阶段3 事实校验).

The report text is prose produced by LLM agents; a number written in it is only
trustworthy if it traces back to the data layer. This module:

1. **extracts** verifiable numbers from the report, anchored by a metric keyword
   (收盘价 / 涨跌幅 / 单位净值 / …) or a holding name + weight;
2. **looks up** the ground-truth value from the (cached, structured) data layer
   built in 阶段1 — ``FundDataService`` returns typed ``Quote``/``FundNAV``/
   ``Holding`` objects, i.e. "工具返回结构化数字而不是自然语言段落";
3. **compares** within a per-metric tolerance and reports a consistency rate
   (1 - 幻觉率) plus the list of mismatches.

The check is a pure function over (report_text, ground_truth) so it is fully
unit-testable without any LLM or network.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from pydantic import BaseModel

from tradingagents.dataflows.cn.schema import Holding
from tradingagents.dataflows.cn.service import FundDataService

# Metric keyword anchors -> canonical metric key. Matched case-insensitively;
# a value immediately after the keyword (optionally after ":"/"：" or "=").
_METRIC_KEYWORDS: dict[str, list[str]] = {
    "close": ["收盘价", "收盘", "close price", "close"],
    "pct_change": ["涨跌幅", "涨跌", "pct change", "change"],
    "unit_nav": ["单位净值", "净值", "unit nav", "nav"],
    "acc_nav": ["累计净值", "accumulated nav", "acc nav"],
}

# Per-metric relative tolerance for price/NAV, and absolute (percentage-point)
# tolerance for percentage figures.
_PRICE_TOLERANCE = 0.02  # 2%
_PCT_TOLERANCE = 0.5     # 0.5 percentage point


@dataclass
class Fact:
    """A verifiable number found in the report."""

    metric: str          # canonical key, e.g. "close" or "holding_weight:贵州茅台"
    value: float
    raw_text: str = ""
    is_percent: bool = False


class FactCheckIssue(BaseModel):
    metric: str
    reported: float
    actual: float | None = None
    tolerance: float = 0.0
    matched: bool = False
    raw_text: str = ""


class FactCheckReport(BaseModel):
    symbol: str
    total_facts: int = 0
    matched: int = 0
    unmatched: int = 0
    issues: list[FactCheckIssue] = []

    @property
    def consistency_rate(self) -> float:
        """一致率 = matched / total；无事实时为 1.0。"""
        return self.matched / self.total_facts if self.total_facts else 1.0

    @property
    def hallucination_rate(self) -> float:
        """幻觉率 = 1 - 一致率。"""
        return 1.0 - self.consistency_rate


def _is_percent_metric(metric: str) -> bool:
    return metric == "pct_change" or metric.startswith("holding_weight")


def _tolerance_for(metric: str) -> float:
    return _PCT_TOLERANCE if _is_percent_metric(metric) else _PRICE_TOLERANCE


def _overlaps(start: int, end: int, spans: list[tuple[int, int]]) -> bool:
    """Whether [start, end) overlaps any already-matched span."""
    return any(not (end <= s or start >= e) for s, e in spans)


def extract_facts(text: str, holdings: list[Holding] | None = None) -> list[Fact]:
    """Extract metric-anchored numbers (and holding weights) from prose.

    Keywords are matched longest-first and each matched span is consumed, so a
    generic keyword ("净值") never double-counts a more specific one
    ("单位净值" / "累计净值").
    """
    facts: list[Fact] = []
    consumed: list[tuple[int, int]] = []

    entries = [(kw, metric) for metric, kws in _METRIC_KEYWORDS.items() for kw in kws]
    entries.sort(key=lambda e: -len(e[0]))  # longest keyword wins first

    for kw, metric in entries:
        # Allow a short run of non-digit filler ("约/为/是/占比") between the
        # keyword and the number, but keep it bounded to avoid cross-sentence hits.
        pattern = rf"{re.escape(kw)}[^0-9%\n]{{0,12}}?(-?\d+(?:\.\d+)?)\s*(%?)"
        for m in re.finditer(pattern, text, re.IGNORECASE):
            if _overlaps(m.start(), m.end(), consumed):
                continue
            consumed.append((m.start(), m.end()))
            facts.append(
                Fact(
                    metric=metric,
                    value=float(m.group(1)),
                    raw_text=m.group(0),
                    is_percent=m.group(2) == "%",
                )
            )

    # Holding weights: a holding name followed by a percentage. The metric key
    # embeds the stock name so it maps 1:1 onto the data layer's ground truth.
    for h in holdings or []:
        pattern = rf"{re.escape(h.stock_name)}[^0-9%\n]{{0,12}}?(-?\d+(?:\.\d+)?)\s*%"
        for m in re.finditer(pattern, text):
            if _overlaps(m.start(), m.end(), consumed):
                continue
            consumed.append((m.start(), m.end()))
            facts.append(
                Fact(
                    metric=f"holding_weight:{h.stock_name}",
                    value=float(m.group(1)),
                    raw_text=m.group(0),
                    is_percent=True,
                )
            )

    return facts


def build_ground_truth(service: FundDataService, symbol: str) -> dict[str, float]:
    """Collect the data layer's latest numbers for a symbol into a lookup dict."""
    truth: dict[str, float] = {}
    quotes = service.get_quotes(symbol)
    if quotes:
        latest = quotes[-1]
        truth["close"] = latest.close
        if latest.pct_change is not None:
            truth["pct_change"] = latest.pct_change

    navs = service.get_nav(symbol)
    if navs:
        latest_nav = navs[-1]
        truth["unit_nav"] = latest_nav.unit_nav
        if latest_nav.acc_nav is not None:
            truth["acc_nav"] = latest_nav.acc_nav

    for h in service.get_holdings(symbol):
        if h.weight is not None:
            truth[f"holding_weight:{h.stock_name}"] = h.weight
    return truth


def check_facts(
    symbol: str,
    report_text: str,
    truth: dict[str, float],
    holdings: list[Holding] | None = None,
) -> FactCheckReport:
    """Run the full fact check and return a report with the consistency rate."""
    facts = extract_facts(report_text, holdings=holdings)
    report = FactCheckReport(symbol=symbol, total_facts=len(facts))

    for fact in facts:
        actual = truth.get(fact.metric)
        tolerance = _tolerance_for(fact.metric)

        if actual is None:
            # No data-layer value to trace this number to -> unverifiable.
            issue = FactCheckIssue(
                metric=fact.metric,
                reported=fact.value,
                actual=None,
                tolerance=tolerance,
                matched=False,
                raw_text=fact.raw_text,
            )
        else:
            delta = abs(fact.value - actual)
            if _is_percent_metric(fact.metric) or fact.is_percent:
                matched = delta <= tolerance
            else:
                matched = delta <= tolerance * abs(actual)
            issue = FactCheckIssue(
                metric=fact.metric,
                reported=fact.value,
                actual=actual,
                tolerance=tolerance,
                matched=matched,
                raw_text=fact.raw_text,
            )

        if issue.matched:
            report.matched += 1
        else:
            report.unmatched += 1
            report.issues.append(issue)

    return report
