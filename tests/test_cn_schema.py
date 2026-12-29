"""Tests for the CN data-layer Pydantic schemas."""

from datetime import date

import pytest
from pydantic import ValidationError

from tradingagents.dataflows.cn.schema import (
    Adjustment,
    DataCategory,
    FundNAV,
    Holding,
    Quote,
)


def test_data_category_values():
    assert DataCategory.values() == ["quote", "nav", "holding", "announce", "news"]


def test_quote_valid():
    q = Quote(
        symbol="510300",
        name="沪深300ETF",
        date=date(2025, 12, 1),
        open=4.646,
        high=4.688,
        low=4.639,
        close=4.687,
        pct_change=1.12,
    )
    assert q.close == 4.687
    assert q.adjustment == Adjustment.NONE
    assert q.source == "akshare"


def test_quote_rejects_extra_fields():
    with pytest.raises(ValidationError):
        Quote(
            symbol="510300",
            date=date(2025, 12, 1),
            open=1.0,
            high=1.1,
            low=0.9,
            close=1.0,
            unexpected_field=123,
        )


def test_quote_requires_ohlc():
    with pytest.raises(ValidationError):
        Quote(symbol="510300", date=date(2025, 12, 1), open=1.0)


def test_nav_optional_fields():
    nav = FundNAV(symbol="510300", date=date(2025, 12, 1), unit_nav=4.689)
    assert nav.acc_nav is None
    assert nav.daily_growth is None


def test_holding_rank_optional():
    h = Holding(
        fund_symbol="510300",
        report_date=date(2025, 6, 30),
        stock_name="贵州茅台",
        stock_code="600519",
        weight=4.74,
    )
    assert h.rank is None
