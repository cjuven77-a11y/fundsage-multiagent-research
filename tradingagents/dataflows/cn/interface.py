"""Unified data-source interface for the domestic (CN) fund data layer.

Defines the ``DataSource`` abstract base class — the single contract every
upstream adapter implements — plus a small registry/factory. The rest of the
system talks to ``get_source()`` and never imports a concrete adapter, which is
what makes the "自研数据层" swappable and independently testable.

The five methods line up with :class:`~tradingagents.dataflows.cn.schema.DataCategory`:

* ``get_quotes``        → QUOTE   (ETF daily bars)
* ``get_nav``           → NAV     (open-end fund net value)
* ``get_holdings``      → HOLDING (periodic-report top holdings)
* ``get_announcements`` → ANNOUNCE
* ``get_news``          → NEWS
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date

from .schema import (
    Adjustment,
    Announcement,
    FundInfo,
    FundNAV,
    FundNews,
    Holding,
    Quote,
)


class DataSourceError(Exception):
    """Base error for the CN data layer."""


class SourceUnavailableError(DataSourceError):
    """The upstream source is unreachable or its interface changed/broke."""


class NoDataError(DataSourceError):
    """The source answered, but returned no usable rows for the request."""


class DataSource(ABC):
    """Contract every domestic data adapter must implement.

    Subclasses set a unique ``name`` and implement the six methods. All methods
    return already-normalized :mod:`schema` objects, never raw vendor frames.
    """

    name: str = ""

    @abstractmethod
    def get_fund_info(self, symbol: str) -> FundInfo:
        """Return instrument identity (name, type, company, tracking index...)."""

    @abstractmethod
    def get_quotes(
        self,
        symbol: str,
        start: date | None = None,
        end: date | None = None,
        adjustment: Adjustment = Adjustment.NONE,
    ) -> list[Quote]:
        """Return daily ETF bars, ascending by date."""

    @abstractmethod
    def get_nav(
        self,
        symbol: str,
        start: date | None = None,
        end: date | None = None,
    ) -> list[FundNAV]:
        """Return open-end fund net-value history, ascending by date."""

    @abstractmethod
    def get_holdings(
        self,
        symbol: str,
        report_date: date | None = None,
    ) -> list[Holding]:
        """Return the latest (or a specific) periodic-report top holdings."""

    @abstractmethod
    def get_announcements(self, symbol: str, limit: int = 50) -> list[Announcement]:
        """Return recent announcements, newest first."""

    @abstractmethod
    def get_news(self, symbol: str = "", limit: int = 50) -> list[FundNews]:
        """Return recent fund/market news."""


# --------------------------------------------------------------------------- #
# Registry
# --------------------------------------------------------------------------- #
_REGISTRY: dict[str, type[DataSource]] = {}


def register(cls: type[DataSource]) -> type[DataSource]:
    """Class decorator registering a concrete ``DataSource`` by its ``name``."""
    if not cls.name:
        raise ValueError(f"DataSource {cls.__name__} must define a non-empty 'name'")
    _REGISTRY[cls.name] = cls
    return cls


def available_sources() -> list[str]:
    """Return the names of adapters imported so far (does not import lazily)."""
    return list(_REGISTRY)


def get_source(name: str = "akshare") -> DataSource:
    """Return a configured ``DataSource`` instance by name.

    The default ``akshare`` adapter is imported lazily so that merely importing
    this module does not pay akshare's slow import cost.
    """
    if name not in _REGISTRY:
        if name == "akshare":
            from . import akshare_source  # noqa: F401  (import side-effect: register)
        else:
            raise DataSourceError(
                f"Unknown data source {name!r}. Available: {available_sources()}"
            )
    if name not in _REGISTRY:
        raise SourceUnavailableError(
            f"Data source {name!r} is not importable in this environment"
        )
    return _REGISTRY[name]()
