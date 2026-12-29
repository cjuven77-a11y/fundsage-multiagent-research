"""Tests for the Parquet cache: save/load, incremental upsert, DuckDB query."""

from datetime import date

import pytest

from tradingagents.dataflows.cn.cache import ParquetCache
from tradingagents.dataflows.cn.schema import DataCategory, Quote


def _quote(d: date, close: float = 4.5) -> Quote:
    return Quote(
        symbol="510300",
        date=d,
        open=close,
        high=close + 0.1,
        low=close - 0.1,
        close=close,
        pct_change=0.5,
    )


@pytest.fixture
def cache(tmp_path):
    return ParquetCache(tmp_path / "data")


def test_save_and_load_roundtrip(cache):
    rows = [_quote(date(2025, 12, 1)), _quote(date(2025, 12, 2), 4.6)]
    cache.save(DataCategory.QUOTE, "510300", rows)

    df = cache.load(DataCategory.QUOTE, "510300")
    assert len(df) == 2
    assert cache.latest_date(DataCategory.QUOTE, "510300") == date(2025, 12, 2)


def test_empty_save_creates_no_file(cache):
    cache.save(DataCategory.QUOTE, "510300", [])
    assert not cache.has(DataCategory.QUOTE, "510300")


def test_upsert_appends_only_newer_rows(cache):
    cache.save(DataCategory.QUOTE, "510300", [_quote(date(2025, 12, 1)), _quote(date(2025, 12, 2))])

    # New rows: one overlap (12-02) and two newer (12-03, 12-04).
    cache.upsert(
        DataCategory.QUOTE,
        "510300",
        [_quote(date(2025, 12, 2), 4.6), _quote(date(2025, 12, 3), 4.7), _quote(date(2025, 12, 4), 4.8)],
    )

    df = cache.load(DataCategory.QUOTE, "510300")
    assert len(df) == 4  # 12-01..12-04, no duplicate 12-02
    assert cache.latest_date(DataCategory.QUOTE, "510300") == date(2025, 12, 4)


def test_upsert_on_empty_cache_writes_all(cache):
    cache.upsert(DataCategory.QUOTE, "510300", [_quote(date(2025, 12, 1))])
    assert len(cache.load(DataCategory.QUOTE, "510300")) == 1


def test_latest_date_none_when_absent(cache):
    assert cache.latest_date(DataCategory.QUOTE, "999999") is None


def test_duckdb_query_views(cache):
    cache.save(DataCategory.QUOTE, "510300", [_quote(date(2025, 12, 1)), _quote(date(2025, 12, 2), 4.6)])
    df = cache.query("SELECT COUNT(*) AS n FROM cn_quote")
    assert df["n"].iloc[0] == 2

    df2 = cache.query("SELECT MAX(close) AS mx FROM cn_quote WHERE symbol = '510300'")
    assert df2["mx"].iloc[0] == pytest.approx(4.6)
