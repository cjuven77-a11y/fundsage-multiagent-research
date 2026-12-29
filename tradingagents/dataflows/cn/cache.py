"""Local caching for the CN fund data layer: Parquet storage + DuckDB queries.

Layout under ``data_dir``::

    data_dir/
      parquet/<category>/<symbol>.parquet      one file per (category, symbol)
      meta/<category>/<symbol>.json            latest-date & row-count metadata

``ParquetCache`` owns the files: writing Pydantic rows to Parquet, reading them
back, and doing *incremental* upserts (only rows newer than the local latest
date are kept, and duplicates are dropped). ``query`` gives a DuckDB read path
over the Parquet files so reports and the fact-checker can aggregate without
hitting the network — which is exactly what makes the layer work offline.
"""

from __future__ import annotations

import json
from collections.abc import Iterable
from datetime import date
from pathlib import Path

import duckdb
import pandas as pd
from pydantic import BaseModel

from .schema import Announcement, DataCategory, FundNAV, FundNews, Holding, Quote

# The date column used for incremental ordering, per category.
_DATE_COL: dict[DataCategory, str] = {
    DataCategory.QUOTE: "date",
    DataCategory.NAV: "date",
    DataCategory.HOLDING: "report_date",
    DataCategory.ANNOUNCE: "announce_date",
    DataCategory.NEWS: "publish_date",
}

# The Pydantic model for each category (used for validation + field order).
_MODEL: dict[DataCategory, type[BaseModel]] = {
    DataCategory.QUOTE: Quote,
    DataCategory.NAV: FundNAV,
    DataCategory.HOLDING: Holding,
    DataCategory.ANNOUNCE: Announcement,
    DataCategory.NEWS: FundNews,
}

# Categories whose rows are naturally date-ordered (for incremental logic).
_ORDERED: set[DataCategory] = {DataCategory.QUOTE, DataCategory.NAV}


def _rows_to_frame(rows: Iterable[BaseModel]) -> pd.DataFrame:
    records = [r.model_dump() for r in rows]
    if not records:
        return pd.DataFrame()
    return pd.DataFrame.from_records(records)


class ParquetCache:
    """Filesystem cache: Parquet files plus per-symbol JSON metadata."""

    def __init__(self, data_dir: str | Path):
        self.data_dir = Path(data_dir)
        self.parquet_dir = self.data_dir / "parquet"
        self.meta_dir = self.data_dir / "meta"
        self.parquet_dir.mkdir(parents=True, exist_ok=True)
        self.meta_dir.mkdir(parents=True, exist_ok=True)

    # -- paths ------------------------------------------------------------- #
    def _parquet_path(self, category: DataCategory, symbol: str) -> Path:
        d = self.parquet_dir / category.value
        d.mkdir(parents=True, exist_ok=True)
        return d / f"{symbol}.parquet"

    def _meta_path(self, category: DataCategory, symbol: str) -> Path:
        d = self.meta_dir / category.value
        d.mkdir(parents=True, exist_ok=True)
        return d / f"{symbol}.json"

    # -- metadata ---------------------------------------------------------- #
    def _read_meta(self, category: DataCategory, symbol: str) -> dict:
        p = self._meta_path(category, symbol)
        if not p.exists():
            return {}
        return json.loads(p.read_text(encoding="utf-8"))

    def _write_meta(self, category: DataCategory, symbol: str, meta: dict) -> None:
        self._meta_path(category, symbol).write_text(
            json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    def latest_date(self, category: DataCategory, symbol: str) -> date | None:
        """Return the latest stored date for a symbol, or None if empty."""
        meta = self._read_meta(category, symbol)
        val = meta.get("latest_date")
        return date.fromisoformat(val) if val else None

    # -- read / write ------------------------------------------------------ #
    def save(self, category: DataCategory, symbol: str, rows: Iterable[BaseModel]) -> Path:
        """Overwrite the symbol's file with the given rows (validated + sorted)."""
        model = _MODEL[category]
        validated = [r if isinstance(r, model) else model.model_validate(r) for r in rows]
        df = _rows_to_frame(validated)
        if df.empty:
            return self._parquet_path(category, symbol)

        date_col = _DATE_COL[category]
        if date_col in df.columns:
            df[date_col] = pd.to_datetime(df[date_col])
            df = df.sort_values(date_col).drop_duplicates(subset=self._dedup_keys(category, df))

        path = self._parquet_path(category, symbol)
        df.to_parquet(path, index=False)

        self._write_meta(
            category,
            symbol,
            {
                "symbol": symbol,
                "category": category.value,
                "rows": len(df),
                "latest_date": str(df[date_col].max().date())
                if date_col in df.columns and not df[date_col].isna().all()
                else None,
            },
        )
        return path

    def upsert(self, category: DataCategory, symbol: str, rows: Iterable[BaseModel]) -> Path:
        """Append only rows newer than the stored latest, de-duplicating.

        Returns the file path. Used for incremental updates so a daily refresh
        fetches just the tail instead of the full history.
        """
        existing = self.load(category, symbol)
        model = _MODEL[category]
        validated = [r if isinstance(r, model) else model.model_validate(r) for r in rows]
        new_df = _rows_to_frame(validated)
        if new_df.empty:
            return self._parquet_path(category, symbol)

        date_col = _DATE_COL[category]
        new_df[date_col] = pd.to_datetime(new_df[date_col])

        if existing.empty:
            return self.save(category, symbol, validated)

        existing[date_col] = pd.to_datetime(existing[date_col])
        latest = existing[date_col].max()
        tail = new_df[new_df[date_col] > latest]

        merged = pd.concat([existing, tail], ignore_index=True)
        merged = merged.drop_duplicates(subset=self._dedup_keys(category, merged))
        merged = merged.sort_values(date_col)

        merged.to_parquet(self._parquet_path(category, symbol), index=False)
        self._write_meta(
            category,
            symbol,
            {
                "symbol": symbol,
                "category": category.value,
                "rows": len(merged),
                "latest_date": str(merged[date_col].max().date()),
            },
        )
        return self._parquet_path(category, symbol)

    def load(self, category: DataCategory, symbol: str) -> pd.DataFrame:
        """Read a symbol's cached data as a DataFrame (empty if not cached)."""
        path = self._parquet_path(category, symbol)
        if not path.exists():
            return pd.DataFrame()
        return pd.read_parquet(path)

    def has(self, category: DataCategory, symbol: str) -> bool:
        return self._parquet_path(category, symbol).exists()

    @staticmethod
    def _dedup_keys(category: DataCategory, df: pd.DataFrame) -> list[str]:
        date_col = _DATE_COL[category]
        keys = ["symbol" if "symbol" in df.columns else "fund_symbol"]
        if date_col in df.columns:
            keys.append(date_col)
        if category == DataCategory.HOLDING and "stock_code" in df.columns:
            keys.append("stock_code")
        return keys

    # -- fund info (single-record metadata) --------------------------------- #
    def save_info(self, symbol: str, info: dict) -> Path:
        p = self.data_dir / "info" / f"{symbol}.json"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
        return p

    def load_info(self, symbol: str) -> dict | None:
        p = self.data_dir / "info" / f"{symbol}.json"
        if not p.exists():
            return None
        return json.loads(p.read_text(encoding="utf-8"))

    # -- DuckDB read path -------------------------------------------------- #
    def query(self, sql: str) -> pd.DataFrame:
        """Run a DuckDB query over the whole Parquet directory.

        The caller can reference files with ``read_parquet(...)`` or rely on the
        ``quote``/``nav``/... views defined below via ``_register_views``.
        """
        con = duckdb.connect()
        try:
            self._register_views(con)
            return con.execute(sql).fetchdf()
        finally:
            con.close()

    def _register_views(self, con: duckdb.DuckDBPyConnection) -> None:
        # read_parquet raises on an empty glob, so only register views for
        # categories that actually have cached files.
        for cat in DataCategory:
            if not any((self.parquet_dir / cat.value).glob("*.parquet")):
                continue
            glob = str(self.parquet_dir / cat.value / "*.parquet")
            view = f"cn_{cat.value}"
            con.execute(
                f"CREATE OR REPLACE VIEW {view} AS "
                f"SELECT * FROM read_parquet('{glob}')"
            )
