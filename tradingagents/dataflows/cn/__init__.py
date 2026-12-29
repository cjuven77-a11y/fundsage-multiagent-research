"""Domestic (CN) fund data layer for FundSage.

Public surface::

    from tradingagents.dataflows.cn import (
        DataCategory, Adjustment,
        FundInfo, Quote, FundNAV, Holding, Announcement, FundNews,
        DataSource, get_source,
        ParquetCache, FundDataService,
        check_quotes, QualityReport,
    )
"""

from .cache import ParquetCache
from .fact_checker import (
    Fact,
    FactCheckIssue,
    FactCheckReport,
    build_ground_truth,
    check_facts,
    extract_facts,
)
from .interface import (
    DataSource,
    DataSourceError,
    NoDataError,
    SourceUnavailableError,
    available_sources,
    get_source,
)
from .quality import QualityIssue, QualityReport, check_quotes
from .schema import (
    Adjustment,
    Announcement,
    DataCategory,
    FundInfo,
    FundNAV,
    FundNews,
    Holding,
    Quote,
)
from .service import FundDataService

__all__ = [
    "DataCategory",
    "Adjustment",
    "FundInfo",
    "Quote",
    "FundNAV",
    "Holding",
    "Announcement",
    "FundNews",
    "DataSource",
    "DataSourceError",
    "NoDataError",
    "SourceUnavailableError",
    "get_source",
    "available_sources",
    "ParquetCache",
    "FundDataService",
    "QualityIssue",
    "QualityReport",
    "check_quotes",
    "Fact",
    "FactCheckIssue",
    "FactCheckReport",
    "build_ground_truth",
    "check_facts",
    "extract_facts",
]
