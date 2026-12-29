"""CLI for the CN fund data layer.

Usage::

    python -m tradingagents.dataflows.cn.cli fetch  --symbol 510300
    python -m tradingagents.dataflows.cn.cli info   --symbol 510300
    python -m tradingagents.dataflows.cn.cli query  --symbol 510300 --category quote
    python -m tradingagents.dataflows.cn.cli report --symbol 510300

``report`` is the acceptance harness for stage 1: it prints a NAV curve summary,
the top-10 holdings, and the data-quality verdict — proving the layer can back
a 510300 / 159915 analysis from local data.
"""

from __future__ import annotations

import argparse
import sys

from .quality import check_holdings, check_nav, check_quotes
from .schema import DataCategory
from .service import FundDataService


def _fmt_nav_summary(navs) -> list[str]:
    if not navs:
        return ["(无净值数据)"]
    first, last = navs[0], navs[-1]
    unit_series = [n.unit_nav for n in navs]
    return [
        f"区间: {first.date} ~ {last.date}  ({len(navs)} 条)",
        f"单位净值: {first.unit_nav:.4f} -> {last.unit_nav:.4f}",
        f"最新累计净值: {last.acc_nav:.4f}" if last.acc_nav is not None else "累计净值: -",
        f"区间涨跌: {(last.unit_nav / first.unit_nav - 1) * 100:.2f}%",
        f"净值高/低: {max(unit_series):.4f} / {min(unit_series):.4f}",
    ]


def cmd_fetch(args) -> int:
    svc = FundDataService(data_dir=args.data_dir)
    info = svc.get_fund_info(args.symbol)
    print(f"基金: {info.name} ({info.symbol}) 类型={info.fund_type}")

    added = svc.refresh_all(args.symbol)
    print(f"增量更新 -> 行情 +{added['quotes']} 条, 净值 +{added['nav']} 条")

    holdings = svc.get_holdings(args.symbol, refresh=True)
    print(f"持仓: {len(holdings)} 条 (前十大)")
    ann = svc.get_announcements(args.symbol, limit=10, refresh=True)
    print(f"公告: {len(ann)} 条")
    return 0


def cmd_info(args) -> int:
    svc = FundDataService(data_dir=args.data_dir)
    info = svc.get_fund_info(args.symbol)
    print(info.model_dump_json(indent=2))
    return 0


def cmd_query(args) -> int:
    svc = FundDataService(data_dir=args.data_dir)
    cat = DataCategory(args.category)
    if cat == DataCategory.QUOTE:
        rows = svc.get_quotes(args.symbol)
    elif cat == DataCategory.NAV:
        rows = svc.get_nav(args.symbol)
    elif cat == DataCategory.HOLDING:
        rows = svc.get_holdings(args.symbol)
    elif cat == DataCategory.ANNOUNCE:
        rows = svc.get_announcements(args.symbol, limit=args.limit)
    else:
        rows = svc.get_news(args.symbol, limit=args.limit)

    for r in rows[: args.limit]:
        print(r.model_dump_json())
    print(f"\n共 {len(rows)} 条 (显示前 {min(args.limit, len(rows))} 条)")
    return 0


def cmd_report(args) -> int:
    svc = FundDataService(data_dir=args.data_dir)
    info = svc.get_fund_info(args.symbol)
    navs = svc.get_nav(args.symbol)
    quotes = svc.get_quotes(args.symbol)
    holdings = svc.get_holdings(args.symbol)

    print(f"===== FundSage 数据层验收报告: {info.name} ({info.symbol}) =====")
    print(f"类型: {info.fund_type}")
    print()

    print("[净值曲线]")
    for line in _fmt_nav_summary(navs):
        print("  " + line)
    nav_report = check_nav(navs)
    print(f"  净值质量: {'PASS' if nav_report.passed else 'FAIL'} "
          f"({len(nav_report.issues)} 个问题)")
    print()

    print("[行情]")
    if quotes:
        print(f"  {len(quotes)} 根日线, 最新收盘 {quotes[-1].close:.3f} "
              f"({quotes[-1].date})")
    q_report = check_quotes(args.symbol, quotes)
    print(f"  行情质量: {'PASS' if q_report.passed else 'FAIL'} "
          f"({len(q_report.issues)} 个问题)")
    for i in q_report.issues[:5]:
        print(f"    - [{i.severity}] {i.rule}: {i.message}")
    print()

    print("[前十大持仓]")
    for h in holdings:
        w = f"{h.weight:.2f}%" if h.weight is not None else "-"
        print(f"  {h.rank:>2}. {h.stock_name:<8} {h.stock_code:<8} 占净值 {w}")
    h_report = check_holdings(holdings)
    print(f"  持仓质量: {'PASS' if h_report.passed else 'FAIL'}")
    print()

    ok = nav_report.passed and q_report.passed and h_report.passed
    print("验收结论:", "通过 ✅" if ok else "存在数据问题 ⚠️")
    return 0 if ok else 1


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="cn-data", description="FundSage 国内基金数据层")
    p.add_argument("--data-dir", default="fund_data", help="缓存目录 (默认 fund_data)")
    sub = p.add_subparsers(dest="cmd", required=True)

    def add_symbol(sp):
        sp.add_argument("--symbol", required=True, help="基金/ETF 代码，如 510300")

    sp_fetch = sub.add_parser("fetch", help="拉取并缓存数据")
    add_symbol(sp_fetch)
    sp_fetch.set_defaults(func=cmd_fetch)

    sp_info = sub.add_parser("info", help="基金基本信息")
    add_symbol(sp_info)
    sp_info.set_defaults(func=cmd_info)

    sp_query = sub.add_parser("query", help="查询缓存数据")
    add_symbol(sp_query)
    sp_query.add_argument("--category", default="quote",
                          choices=DataCategory.values(), help="数据类别")
    sp_query.add_argument("--limit", type=int, default=10)
    sp_query.set_defaults(func=cmd_query)

    sp_report = sub.add_parser("report", help="端到端验收报告")
    add_symbol(sp_report)
    sp_report.set_defaults(func=cmd_report)

    args = p.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
