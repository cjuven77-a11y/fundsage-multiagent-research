"""Tests for the number-level fact checker (阶段3 事实校验)."""

from datetime import date
from types import SimpleNamespace

from tradingagents.dataflows.cn.fact_checker import (
    build_ground_truth,
    check_facts,
    extract_facts,
)
from tradingagents.dataflows.cn.schema import FundNAV, Holding, Quote


def test_extract_metric_anchored_facts():
    text = "收盘价 4.76，涨跌幅 1.12%，单位净值 4.689，累计净值 2.02"
    facts = extract_facts(text)
    metrics = {f.metric: f.value for f in facts}
    assert metrics["close"] == 4.76
    assert metrics["pct_change"] == 1.12
    assert metrics["unit_nav"] == 4.689
    assert metrics["acc_nav"] == 2.02


def test_extract_english_keywords():
    facts = extract_facts("close price 4.76 and nav 4.689")
    metrics = {f.metric: f.value for f in facts}
    assert metrics["close"] == 4.76
    assert metrics["unit_nav"] == 4.689


def test_extract_holding_weight():
    h = Holding(
        fund_symbol="510300", report_date=date(2026, 9, 30),
        stock_name="贵州茅台", weight=4.74,
    )
    facts = extract_facts("前十大持仓：贵州茅台 4.74%", holdings=[h])
    assert any(f.metric == "holding_weight:贵州茅台" and f.value == 4.74 for f in facts)


def test_check_facts_all_consistent():
    truth = {"close": 4.76, "pct_change": 1.12, "unit_nav": 4.689}
    report = check_facts("510300", "收盘价 4.76，涨跌幅 1.12%，单位净值 4.689", truth)
    assert report.matched == 3
    assert report.unmatched == 0
    assert report.consistency_rate == 1.0
    assert report.hallucination_rate == 0.0


def test_check_facts_detects_hallucination():
    truth = {"close": 4.76}
    report = check_facts("510300", "收盘价 99.99", truth)
    assert report.unmatched == 1
    assert report.issues[0].actual == 4.76
    assert report.consistency_rate == 0.0
    assert report.hallucination_rate == 1.0


def test_check_facts_unverifiable_metric():
    truth = {"close": 4.76}  # no acc_nav
    report = check_facts("510300", "累计净值 2.02", truth)
    assert report.total_facts == 1
    assert report.unmatched == 1
    assert report.issues[0].actual is None


def test_check_facts_price_tolerance():
    truth = {"close": 4.76}
    # Within 2% tolerance
    report = check_facts("510300", "收盘价 4.78", truth)
    assert report.matched == 1


def test_check_facts_partial_consistency():
    truth = {"close": 4.76, "unit_nav": 4.689}
    text = "收盘价 4.76，单位净值 9.99"  # close correct, nav wrong
    report = check_facts("510300", text, truth)
    assert report.matched == 1
    assert report.unmatched == 1
    assert report.consistency_rate == 0.5


def test_build_ground_truth_from_service():
    q = Quote(
        symbol="510300", date=date(2026, 12, 28),
        open=3.9, high=4.0, low=3.9, close=3.971, pct_change=-0.44,
    )
    n = FundNAV(symbol="510300", date=date(2026, 12, 28), unit_nav=3.9771, acc_nav=1.8017)
    h = Holding(
        fund_symbol="510300", report_date=date(2026, 9, 30),
        stock_name="贵州茅台", weight=3.09,
    )
    service = SimpleNamespace(
        get_quotes=lambda s: [q],
        get_nav=lambda s: [n],
        get_holdings=lambda s: [h],
    )
    truth = build_ground_truth(service, "510300")
    assert truth["close"] == 3.971
    assert truth["pct_change"] == -0.44
    assert truth["unit_nav"] == 3.9771
    assert truth["holding_weight:贵州茅台"] == 3.09


def test_empty_report_is_consistent():
    report = check_facts("510300", "", {"close": 4.76})
    assert report.total_facts == 0
    assert report.consistency_rate == 1.0
