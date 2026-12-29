"""Service layer: glues a ``DataSource`` and a ``ParquetCache`` together.

This is the "自研数据层" entry point. It gives every category a *cached read*
path (offline-friendly) and an *incremental refresh* path (only the tail is
fetched), so:

* a normal read prefers the local Parquet cache and only hits the network when
  the symbol isn't cached yet or the caller explicitly asks for ``refresh``;
* ``refresh_*`` advances the cache by fetching just the rows newer than the
  stored latest date — the increment the cache layer's ``upsert`` implements.
"""

from __future__ import annotations

from datetime import date, timedelta

from .cache import ParquetCache
from .interface import DataSource, NoDataError, get_source
from .schema import (
    Announcement,
    DataCategory,
    FundInfo,
    FundNAV,
    FundNews,
    Holding,
    Quote,
)

_MODEL = {
    DataCategory.QUOTE: Quote,
    DataCategory.NAV: FundNAV,
    DataCategory.HOLDING: Holding,
    DataCategory.ANNOUNCE: Announcement,
    DataCategory.NEWS: FundNews,
}


def _frame_to_models(df, model):
    return [model.model_validate(r) for r in df.to_dict("records")]


class FundDataService:
    """Cached access to domestic fund data via a pluggable ``DataSource``."""

    def __init__(
        self,
        source: DataSource | None = None,
        cache: ParquetCache | None = None,
        data_dir: str | None = None,
    ):
        self.source = source or get_source("akshare")
        self.cache = cache or ParquetCache(data_dir or "fund_data")

    # -- reads (cache-first) ---------------------------------------------- #
    def get_fund_info(self, symbol: str) -> FundInfo:
        cached = self.cache.load_info(symbol)
        if cached:
            return FundInfo.model_validate(cached)
        info = self.source.get_fund_info(symbol)
        self.cache.save_info(symbol, info.model_dump(mode="json"))
        return info

    def get_quotes(self, symbol: str, start=None, end=None, refresh: bool = False) -> list[Quote]:
        if not refresh and self.cache.has(DataCategory.QUOTE, symbol):
            df = self.cache.load(DataCategory.QUOTE, symbol)
            return _frame_to_models(df, Quote)
        rows = self.source.get_quotes(symbol, start=start, end=end)
        if rows:
            self.cache.save(DataCategory.QUOTE, symbol, rows)
        return rows

    def get_nav(self, symbol: str, start=None, end=None, refresh: bool = False) -> list[FundNAV]:
        if not refresh and self.cache.has(DataCategory.NAV, symbol):
            return _frame_to_models(self.cache.load(DataCategory.NAV, symbol), FundNAV)
        rows = self.source.get_nav(symbol, start=start, end=end)
        if rows:
            self.cache.save(DataCategory.NAV, symbol, rows)
        return rows

    def get_holdings(self, symbol: str, report_date=None, refresh: bool = False) -> list[Holding]:
        if not refresh and self.cache.has(DataCategory.HOLDING, symbol):
            return _frame_to_models(
                self.cache.load(DataCategory.HOLDING, symbol), Holding
            )
        rows = self.source.get_holdings(symbol, report_date=report_date)
        if rows:
            self.cache.save(DataCategory.HOLDING, symbol, rows)
        return rows

    def get_announcements(self, symbol: str, limit: int = 50, refresh: bool = False) -> list[Announcement]:
        if not refresh and self.cache.has(DataCategory.ANNOUNCE, symbol):
            return _frame_to_models(
                self.cache.load(DataCategory.ANNOUNCE, symbol), Announcement
            )[:limit]
        rows = self.source.get_announcements(symbol, limit=limit)
        if rows:
            self.cache.save(DataCategory.ANNOUNCE, symbol, rows)
        return rows

    def get_news(self, symbol: str = "", limit: int = 50, refresh: bool = False) -> list[FundNews]:
        if not refresh and symbol and self.cache.has(DataCategory.NEWS, symbol):
            return _frame_to_models(self.cache.load(DataCategory.NEWS, symbol), FundNews)[:limit]
        rows = self.source.get_news(symbol=symbol, limit=limit)
        if rows and symbol:
            self.cache.save(DataCategory.NEWS, symbol, rows)
        return rows

    # -- incremental refresh ---------------------------------------------- #
    def refresh_quotes(self, symbol: str) -> int:
        latest = self.cache.latest_date(DataCategory.QUOTE, symbol)
        start = (latest + timedelta(days=1)) if latest else date(2000, 1, 1)
        try:
            rows = self.source.get_quotes(symbol, start=start, end=date.today())
        except NoDataError:
            return 0  # already up to date
        if rows:
            self.cache.upsert(DataCategory.QUOTE, symbol, rows)
        return len(rows)

    def refresh_nav(self, symbol: str) -> int:
        latest = self.cache.latest_date(DataCategory.NAV, symbol)
        start = (latest + timedelta(days=1)) if latest else date(2000, 1, 1)
        try:
            rows = self.source.get_nav(symbol, start=start, end=date.today())
        except NoDataError:
            return 0
        if rows:
            self.cache.upsert(DataCategory.NAV, symbol, rows)
        return len(rows)

    def refresh_all(self, symbol: str) -> dict[str, int]:
        """Refresh the cached categories for a symbol; returns rows added each."""
        return {
            "quotes": self.refresh_quotes(symbol),
            "nav": self.refresh_nav(symbol),
        }
