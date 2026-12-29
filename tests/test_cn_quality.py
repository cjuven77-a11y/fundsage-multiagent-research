"""Tests for the CN data-quality checks."""

from datetime import date

import pandas as pd

from tradingagents.dataflows.cn.quality import (
    check_field_alignment,
    check_holdings,
    check_monotonic_dates,
    check_nav,
    check_outliers,
    check_quotes,
    check_trading_day_gaps,
)
from tradingagents.dataflows.cn.schema import DataCategory, FundNAV, Holding, Quote


def _quote(d: date, close=4.5, pct=None, high=None, low=None) -> Quote:
    return Quote(
        symbol="510300",
        date=d,
        open=close,
        high=high if high is not None else close + 0.1,
        low=low if low is not None else close - 0.1,
        close=close,
        pct_change=pct,
    )


def test_field_alignment_missing_column():
    df = pd.DataFrame([{"date": "2025-12-01"}])
    issues = check_field_alignment(DataCategory.QUOTE, "510300", df)
    assert any(i.rule == "missing_columns" for i in issues)


def test_field_alignment_empty():
    issues = check_field_alignment(DataCategory.QUOTE, "510300", pd.DataFrame())
    assert any(i.rule == "empty_data" for i in issues)


def test_outliers_nonpositive_price():
    issues = check_outliers([_quote(date(2025, 12, 1), close=-1.0)])
    assert any(i.rule == "nonpositive_price" for i in issues)


def test_outliers_impossible_pct_change():
    issues = check_outliers([_quote(date(2025, 12, 1), pct=99.0)])
    assert any(i.rule == "pct_change_impossible" for i in issues)


def test_ohlc_inconsistency():
    # high below the close
    issues = check_outliers([_quote(date(2025, 12, 1), close=5.0, high=4.9)])
    assert any(i.rule == "ohlc_inconsistent" for i in issues)


def test_monotonic_dates_duplicate():
    issues = check_monotonic_dates(
        [_quote(date(2025, 12, 1)), _quote(date(2025, 12, 1)), _quote(date(2025, 12, 2))]
    )
    assert any(i.rule == "dates_not_increasing" for i in issues)


def test_trading_day_gap():
    cal = [date(2025, 12, 1), date(2025, 12, 2), date(2025, 12, 3), date(2025, 12, 4)]
    quotes = [_quote(date(2025, 12, 1)), _quote(date(2025, 12, 4))]  # missing 12-02, 12-03
    issues = check_trading_day_gaps(quotes, cal)
    assert any(i.rule == "missing_trading_day" for i in issues)


def test_trading_day_gap_no_calendar_skipped():
    assert check_trading_day_gaps([_quote(date(2025, 12, 1))], None) == []


def test_quotes_report_passes_clean_data():
    cal = [date(2025, 12, 1), date(2025, 12, 2)]
    quotes = [_quote(date(2025, 12, 1)), _quote(date(2025, 12, 2))]
    report = check_quotes("510300", quotes, cal)
    assert report.passed


def test_nav_nonpositive():
    navs = [FundNAV(symbol="510300", date=date(2025, 12, 1), unit_nav=0.0)]
    report = check_nav(navs)
    assert not report.passed


def test_holding_weight_out_of_range():
    holdings = [Holding(fund_symbol="510300", report_date=date(2025, 6, 30), stock_name="X", weight=120.0)]
    report = check_holdings(holdings)
    assert not report.passed
