"""Unified Pydantic schemas for the domestic (CN) fund data layer.

These models are the *contract* between the data layer and everything above it
(the orchestration graph, the report generator, the fact-checker). Every
upstream source (akshare now, others later) must return these shapes, so the
rest of the system never has to care about vendor-specific column names.

The five categories mirror the design in ``DataCategory``:

* ``QUOTE``  — daily OHLCV bars for exchange-traded funds (ETF)
* ``NAV``    — open-end fund unit net value history
* ``HOLDING``— periodic-report top holdings (前十大持仓)
* ``ANNOUNCE``— fund announcements / filings
* ``NEWS``   — fund & market news

Every row carries ``source`` (which adapter produced it) and ``fetched_at``
(when), so a downstream fact-checker can trace any number back to its origin.
"""

from __future__ import annotations

from datetime import date, datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class DataCategory(str, Enum):
    """The five unified data-source categories for domestic funds."""

    QUOTE = "quote"       # 日线行情 (ETF)
    NAV = "nav"           # 单位净值 (公募/ETF 联接)
    HOLDING = "holding"   # 季报持仓
    ANNOUNCE = "announce"  # 公告
    NEWS = "news"         # 新闻

    @classmethod
    def values(cls) -> list[str]:
        return [c.value for c in cls]


class Adjustment(str, Enum):
    """复权口径 for daily bars."""

    NONE = "none"        # 不复权
    QFQ = "qfq"          # 前复权
    HFQ = "hfq"          # 后复权


# --------------------------------------------------------------------------- #
# Fund identity
# --------------------------------------------------------------------------- #
class FundInfo(BaseModel):
    """Static identity of a fund/ETF (a.k.a. instrument metadata)."""

    model_config = ConfigDict(extra="forbid")

    symbol: str = Field(..., description="基金/ETF 代码，如 510300、159915")
    name: str = Field(..., description="基金简称，如 沪深300ETF")
    fund_type: str = Field(default="", description="类型：ETF/指数型/股票型/混合型/债券型/货币型")
    company: str = Field(default="", description="基金公司")
    manager: str = Field(default="", description="基金经理")
    tracking_index: str = Field(default="", description="跟踪指数，如 沪深300")
    inception_date: date | None = Field(default=None, description="成立日期")
    total_size: float | None = Field(default=None, description="最新规模（亿元）")
    source: str = Field(default="", description="来源适配器名，如 akshare")
    fetched_at: datetime = Field(default_factory=datetime.now)


# --------------------------------------------------------------------------- #
# QUOTE: daily OHLCV bars
# --------------------------------------------------------------------------- #
class Quote(BaseModel):
    """One daily bar for an ETF."""

    model_config = ConfigDict(extra="forbid")

    symbol: str
    name: str = ""
    date: date
    open: float
    high: float
    low: float
    close: float
    volume: float = 0.0
    amount: float = 0.0
    pct_change: float | None = None
    turnover: float | None = None
    adjustment: Adjustment = Adjustment.NONE
    source: str = "akshare"
    fetched_at: datetime = Field(default_factory=datetime.now)


# --------------------------------------------------------------------------- #
# NAV: open-end fund net value
# --------------------------------------------------------------------------- #
class FundNAV(BaseModel):
    """One net-value record for an open-end fund."""

    model_config = ConfigDict(extra="forbid")

    symbol: str
    name: str = ""
    date: date
    unit_nav: float = Field(..., description="单位净值")
    acc_nav: float | None = Field(default=None, description="累计净值")
    daily_growth: float | None = Field(default=None, description="日增长率(%)")
    source: str = "akshare"
    fetched_at: datetime = Field(default_factory=datetime.now)


# --------------------------------------------------------------------------- #
# HOLDING: periodic-report top holdings
# --------------------------------------------------------------------------- #
class Holding(BaseModel):
    """One top-holding row from a periodic report."""

    model_config = ConfigDict(extra="forbid")

    fund_symbol: str = Field(..., description="基金代码")
    fund_name: str = ""
    report_date: date = Field(..., description="报告期，如 2025-06-30")
    stock_code: str = ""
    stock_name: str = ""
    weight: float | None = Field(default=None, description="占净值比例(%)")
    market_value: float | None = Field(default=None, description="持仓市值(元)")
    shares: float | None = Field(default=None, description="持股数(股)")
    rank: int | None = Field(default=None, description="持仓排名，1 为第一大")
    source: str = "akshare"
    fetched_at: datetime = Field(default_factory=datetime.now)


# --------------------------------------------------------------------------- #
# ANNOUNCE: fund announcements
# --------------------------------------------------------------------------- #
class Announcement(BaseModel):
    """One fund announcement / filing."""

    model_config = ConfigDict(extra="forbid")

    fund_symbol: str = ""
    fund_name: str = ""
    title: str
    announce_date: date | None = None
    category: str = Field(default="", description="类型：定期报告/临时公告/分红/申赎")
    url: str = ""
    source: str = "akshare"
    fetched_at: datetime = Field(default_factory=datetime.now)


# --------------------------------------------------------------------------- #
# NEWS: fund & market news
# --------------------------------------------------------------------------- #
class FundNews(BaseModel):
    """One news item (optionally tied to a fund)."""

    model_config = ConfigDict(extra="forbid")

    fund_symbol: str = ""
    title: str
    publish_date: date | None = None
    source_name: str = Field(default="", description="媒体/来源")
    content: str = ""
    url: str = ""
    source: str = "akshare"
    fetched_at: datetime = Field(default_factory=datetime.now)
