"""akshare-backed implementation of the CN ``DataSource`` contract.

Maps akshare's Chinese column names and raw frames onto the unified
:mod:`schema` models. Every method converts vendor quirks (Chinese headers,
``YYYYMMDD`` date strings, "季度" labels, percent columns) into clean typed
objects, and every upstream failure becomes a :class:`~.interface.DataSourceError`
so callers can react uniformly.

The adapter deliberately keeps an in-memory name/type cache (from the full
exchange-fund list) so resolving a symbol's display name does not hammer the
EastMoney endpoints — those rate-limit aggressively (``Push2RateLimitError``),
which is exactly why the cache layer above this exists.
"""

from __future__ import annotations

import logging
import re
from datetime import date, datetime

import akshare as ak

from .interface import DataSource, NoDataError, SourceUnavailableError, register
from .schema import (
    Adjustment,
    Announcement,
    FundInfo,
    FundNAV,
    FundNews,
    Holding,
    Quote,
)

logger = logging.getLogger(__name__)

# akshare's daily-bar adjustment strings -> our Adjustment enum.
_ADJUST_MAP = {
    Adjustment.NONE: "",
    Adjustment.QFQ: "qfq",
    Adjustment.HFQ: "hfq",
}

_QUARTER_END = {1: (3, 31), 2: (6, 30), 3: (9, 30), 4: (12, 31)}

_QUARTER_RE = re.compile(r"(\d{4})年([1-4])季度")


def _sina_symbol(symbol: str) -> str:
    """Map a bare ETF code to Sina's exchange-prefixed form.

    Shanghai ETFs start with 5 (510300, 588000, ...) → ``sh``; Shenzhen ETFs
    start with 1 (159915, 159919, ...) → ``sz``.
    """
    return ("sh" if symbol.startswith("5") else "sz") + symbol


def _to_date(value) -> date | None:
    """Coerce a pandas/datetime/str value to ``date``; None on failure."""
    if value is None:
        return None
    if isinstance(value, date):
        return value
    if isinstance(value, datetime):
        return value.date()
    s = str(value).strip()
    for fmt in ("%Y-%m-%d", "%Y%m%d", "%Y/%m/%d"):
        try:
            return datetime.strptime(s[:10], fmt).date()
        except ValueError:
            continue
    return None


def _ymd(d: date) -> str:
    return d.strftime("%Y%m%d")


@register
class AkshareDataSource(DataSource):
    name = "akshare"

    def __init__(self):
        self._name_cache: dict[str, tuple[str, str]] = {}

    # -- helpers ----------------------------------------------------------- #
    def _resolve_name(self, symbol: str) -> tuple[str, str]:
        """Return (name, fund_type) for a symbol, consulting the full list once."""
        if symbol not in self._name_cache:
            try:
                df = ak.fund_exchange_nav_em()
                self._name_cache = {
                    row["基金代码"]: (row["基金简称"], row["类型"])
                    for _, row in df.iterrows()
                }
            except Exception as e:  # pragma: no cover - network dependent
                raise SourceUnavailableError(f"无法获取场内基金列表: {e}") from e
        return self._name_cache.get(symbol, ("", ""))

    @staticmethod
    def _guard_no_data(rows: list, symbol: str, what: str):
        if not rows:
            raise NoDataError(f"akshare 未返回 {symbol} 的{what}数据")

    # -- DataSource contract ---------------------------------------------- #
    def get_fund_info(self, symbol: str) -> FundInfo:
        name, ftype = self._resolve_name(symbol)
        if not name:
            raise NoDataError(f"未找到基金代码 {symbol} 的信息")
        return FundInfo(symbol=symbol, name=name, fund_type=ftype, source=self.name)

    def get_quotes(
        self,
        symbol: str,
        start: date | None = None,
        end: date | None = None,
        adjustment: Adjustment = Adjustment.NONE,
    ) -> list[Quote]:
        start = start or date(2000, 1, 1)
        end = end or date.today()

        # Primary: EastMoney (full fields incl. pct_change/turnover). Fall back
        # to Sina (OHLCV only) when EastMoney's push2 endpoint rate-limits — a
        # single vendor must never block the whole layer.
        try:
            return self._quotes_from_em(symbol, start, end, adjustment)
        except (SourceUnavailableError, NoDataError) as e:
            logger.warning("EastMoney 行情不可用，降级到新浪源: %s", e)
        try:
            return self._quotes_from_sina(symbol, start, end, adjustment)
        except Exception as e2:
            raise SourceUnavailableError(f"ETF 行情拉取失败（东财/新浪均失败）: {e2}") from e2

    def _quotes_from_em(
        self,
        symbol: str,
        start: date,
        end: date,
        adjustment: Adjustment,
    ) -> list[Quote]:
        try:
            df = ak.fund_etf_hist_em(
                symbol=symbol,
                period="daily",
                start_date=_ymd(start),
                end_date=_ymd(end),
                adjust=_ADJUST_MAP[adjustment],
            )
        except Exception as e:  # rate-limit / network / interface change
            raise SourceUnavailableError(f"ETF 行情拉取失败: {e}") from e

        name, _ = self._resolve_name(symbol)
        rows = [
            Quote(
                symbol=symbol,
                name=name,
                date=_to_date(r["日期"]),
                open=float(r["开盘"]),
                high=float(r["最高"]),
                low=float(r["最低"]),
                close=float(r["收盘"]),
                volume=float(r["成交量"]),
                amount=float(r["成交额"]),
                pct_change=_float_or_none(r.get("涨跌幅")),
                turnover=_float_or_none(r.get("换手率")),
                adjustment=adjustment,
                source="akshare-em",
            )
            for _, r in df.iterrows()
        ]
        self._guard_no_data(rows, symbol, "行情")
        return rows

    def _quotes_from_sina(
        self,
        symbol: str,
        start: date,
        end: date,
        adjustment: Adjustment,
    ) -> list[Quote]:
        # Sina returns the full history with no date filter; slice locally.
        sina = _sina_symbol(symbol)
        try:
            df = ak.fund_etf_hist_sina(symbol=sina)
        except Exception as e:
            raise SourceUnavailableError(f"新浪行情拉取失败: {e}") from e

        name, _ = self._resolve_name(symbol)
        rows: list[Quote] = []
        for _, r in df.iterrows():
            d = _to_date(r["date"])
            if d is None or d < start or d > end:
                continue
            rows.append(
                Quote(
                    symbol=symbol,
                    name=name,
                    date=d,
                    open=float(r["open"]),
                    high=float(r["high"]),
                    low=float(r["low"]),
                    close=float(r["close"]),
                    volume=float(r["volume"]),
                    amount=float(r["amount"]),
                    pct_change=None,
                    turnover=None,
                    adjustment=Adjustment.NONE,  # Sina has no复权 bars
                    source="akshare-sina",
                )
            )
        self._guard_no_data(rows, symbol, "行情")
        return rows

    def get_nav(
        self,
        symbol: str,
        start: date | None = None,
        end: date | None = None,
    ) -> list[FundNAV]:
        start = start or date(2000, 1, 1)
        end = end or date.today()
        try:
            df = ak.fund_exchange_nav_hist_em(
                fund=symbol, start_date=_ymd(start), end_date=_ymd(end)
            )
        except Exception as e:
            raise SourceUnavailableError(f"基金净值拉取失败: {e}") from e

        name, _ = self._resolve_name(symbol)
        rows = [
            FundNAV(
                symbol=symbol,
                name=name,
                date=_to_date(r["净值日期"]),
                unit_nav=float(r["单位净值"]),
                acc_nav=_float_or_none(r.get("累计净值")),
                daily_growth=_float_or_none(r.get("日增长率")),
                source=self.name,
            )
            for _, r in df.iterrows()
        ]
        self._guard_no_data(rows, symbol, "净值")
        return rows

    def get_holdings(
        self,
        symbol: str,
        report_date: date | None = None,
    ) -> list[Holding]:
        year = (report_date or date.today()).year
        df = None
        # Walk back up to 3 years: the current year may have no disclosed
        # quarterly holdings yet (or the endpoint returns an empty frame).
        for y in (year, year - 1, year - 2):
            try:
                frame = ak.fund_portfolio_hold_em(symbol=symbol, date=str(y))
            except Exception as e:
                raise SourceUnavailableError(f"基金持仓拉取失败: {e}") from e
            if not frame.empty:
                df = frame
                break

        if df is None or df.empty:
            self._guard_no_data([], symbol, "持仓")

        name, _ = self._resolve_name(symbol)

        # Pick the target quarter: explicit report_date, else the latest one.
        rows: list[Holding] = []
        for _, r in df.iterrows():
            q = _QUARTER_RE.search(str(r["季度"]))
            if not q:
                continue
            y, qn = int(q.group(1)), int(q.group(2))
            rp = date(y, *_QUARTER_END[qn])
            if report_date is not None and rp != report_date:
                continue
            rows.append(
                Holding(
                    fund_symbol=symbol,
                    fund_name=name,
                    report_date=rp,
                    stock_code=str(r.get("股票代码", "")),
                    stock_name=str(r.get("股票名称", "")),
                    weight=_float_or_none(r.get("占净值比例")),
                    market_value=_float_or_none(r.get("持仓市值")),
                    shares=_float_or_none(r.get("持股数")),
                    rank=_int_or_none(r.get("序号")),
                    source=self.name,
                )
            )

        if report_date is None and rows:
            latest = max(h.report_date for h in rows)
            rows = [h for h in rows if h.report_date == latest]

        # Top-ten only (前十大持仓): rank by weight then re-number 1..10. The
        # vendor's "序号" column is not a within-quarter rank for some years, so
        # we derive the rank ourselves from the holding weight.
        rows = sorted(
            rows, key=lambda h: h.weight if h.weight is not None else -1.0, reverse=True
        )[:10]
        for i, h in enumerate(rows, start=1):
            h.rank = i
        self._guard_no_data(rows, symbol, "持仓")
        return rows

    def get_announcements(self, symbol: str, limit: int = 50) -> list[Announcement]:
        rows: list[Announcement] = []
        name, _ = self._resolve_name(symbol)
        for category, fetch in (
            ("定期报告", ak.fund_announcement_report_em),
            ("分红", ak.fund_announcement_dividend_em),
            ("人事", ak.fund_announcement_personnel_em),
        ):
            try:
                df = fetch(symbol=symbol)
            except Exception:
                continue  # a missing category should not abort the others
            for _, r in df.iterrows():
                rows.append(
                    Announcement(
                        fund_symbol=symbol,
                        fund_name=name or str(r.get("基金名称", "")),
                        title=str(r.get("公告标题", "")),
                        announce_date=_to_date(r.get("公告日期")),
                        category=category,
                        url="",
                        source=self.name,
                    )
                )
        rows.sort(key=lambda a: a.announce_date or date.min, reverse=True)
        return rows[:limit]

    def get_news(self, symbol: str = "", limit: int = 50) -> list[FundNews]:
        try:
            df = ak.stock_news_em(symbol=symbol) if symbol else ak.stock_news_global_em()
        except Exception as e:
            raise SourceUnavailableError(f"新闻拉取失败: {e}") from e

        rows: list[FundNews] = []
        for _, r in df.iterrows():
            rows.append(
                FundNews(
                    fund_symbol=symbol,
                    title=str(r.get("新闻标题", r.get("标题", ""))),
                    publish_date=_to_date(r.get("发布时间")),
                    source_name=str(r.get("文章来源", "")),
                    content=str(r.get("新闻内容", "")),
                    url=str(r.get("新闻链接", "")),
                    source=self.name,
                )
            )
        return rows[:limit]


def _float_or_none(v) -> float | None:
    if v is None:
        return None
    try:
        f = float(v)
        return f if f == f else None  # NaN guard
    except (TypeError, ValueError):
        return None


def _int_or_none(v) -> int | None:
    if v is None:
        return None
    try:
        return int(v)
    except (TypeError, ValueError):
        return None
