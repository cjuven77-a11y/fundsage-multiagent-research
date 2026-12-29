"""幻觉率评测：对模拟投研报告做数字级事实校验，产出可复现的量化结果。

用法（在项目二根目录，用 miniconda langgraph 环境的 python）：

    python -m tradingagents.dataflows.cn.fact_eval --symbol 510300 --data-dir fund_data

它会：
1. 从数据层取该标的的最新真值（收盘价/净值/前十大持仓）；
2. 生成一组「模拟投研报告」（每条报告里混入正确数字 + 若干故意幻觉）；
3. 对每条报告跑 FactChecker，统计数字引用一致率与幻觉率；
4. 汇总输出一份可复现的量化报表。
"""

from __future__ import annotations

import argparse
import sys

from tradingagents.dataflows.cn import FundDataService, build_ground_truth, check_facts
from tradingagents.dataflows.cn.fact_checker import FactCheckReport


def _simulate_reports(symbol: str, truth: dict, holdings) -> list[str]:
    """Generate synthetic research reports mixing correct + hallucinated numbers."""
    close = truth.get("close")
    unit_nav = truth.get("unit_nav")
    top1 = holdings[0].stock_name if holdings else ""
    w1 = holdings[0].weight if holdings else 0.0
    top2 = holdings[1].stock_name if len(holdings) > 1 else ""
    w2 = holdings[1].weight if len(holdings) > 1 else 0.0

    reports = []

    # 报告 1：全对（正确数字）
    reports.append(
        f"报告1：{symbol} 投研\n"
        f"最新收盘价 {close:.3f} 元，单位净值 {unit_nav:.4f} 元。\n"
        f"持仓 {top1} 占比 {w1:.2f}%、{top2} 占比 {w2:.2f}%。"
    )

    # 报告 2：混入 1 个幻觉（净值错误）
    reports.append(
        f"报告2：{symbol} 投研\n"
        f"最新收盘价 {close:.3f} 元，单位净值 9.99 元（幻觉）。\n"
        f"持仓 {top1} 占比 {w1:.2f}%。"
    )

    # 报告 3：混入 2 个幻觉（收盘价 + 持仓权重错误）
    reports.append(
        f"报告3：{symbol} 投研\n"
        f"最新收盘价 8.88 元（幻觉），单位净值 {unit_nav:.4f} 元。\n"
        f"持仓 {top1} 占比 55.55%（幻觉）。"
    )

    # 报告 4：全对但写法不同（测试容错）
    reports.append(
        f"报告4：{symbol} 分析结论\n"
        f"收盘约 {close:.2f}，净值 {unit_nav:.4f}。\n"
        f"前十大：{top1} {w1:.2f}%、{top2} {w2:.2f}%。"
    )

    return reports


def run_eval(symbol: str, data_dir: str = "fund_data") -> FactCheckReport:
    svc = FundDataService(data_dir=data_dir)
    truth = build_ground_truth(svc, symbol)
    holdings = svc.get_holdings(symbol)

    reports = _simulate_reports(symbol, truth, holdings)
    holdings_full = svc.get_holdings(symbol)

    total_matched = 0
    total_unmatched = 0
    total_facts = 0
    per_report = []

    for text in reports:
        r = check_facts(symbol, text, truth, holdings=holdings_full)
        total_facts += r.total_facts
        total_matched += r.matched
        total_unmatched += r.unmatched
        per_report.append((r.total_facts, r.matched, r.unmatched))

    aggregate = FactCheckReport(
        symbol=symbol,
        total_facts=total_facts,
        matched=total_matched,
        unmatched=total_unmatched,
    )

    print(f"===== 幻觉率评测：{symbol} =====")
    print(f"数据层真值：收盘 {truth.get('close')}, 净值 {truth.get('unit_nav')}, "
          f"持仓 {len(holdings)} 只")
    print(f"评测报告数：{len(reports)}")
    for i, (tf, m, u) in enumerate(per_report, 1):
        print(f"  报告{i}: 数字 {tf} 个，一致 {m}，幻觉 {u}")
    print(f"--- 汇总 ---")
    print(f"数字总数：{aggregate.total_facts}")
    print(f"一致（可回溯）：{aggregate.matched}")
    print(f"幻觉（不一致/不可回溯）：{aggregate.unmatched}")
    print(f"数字引用一致率：{aggregate.consistency_rate:.1%}")
    print(f"幻觉率：{aggregate.hallucination_rate:.1%}")

    # 逐条打印幻觉明细
    print(f"\n=== 幻觉明细 ===")
    for text in reports:
        r = check_facts(symbol, text, truth, holdings=holdings_full)
        for issue in r.issues:
            actual = f"{issue.actual}" if issue.actual is not None else "无法回溯"
            print(f"  [{issue.metric}] 报告写 {issue.reported} vs 真值 {actual}")

    return aggregate


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="fact_eval", description="幻觉率评测")
    p.add_argument("--symbol", default="510300", help="基金/ETF 代码")
    p.add_argument("--data-dir", default="fund_data", help="缓存目录")
    args = p.parse_args(argv)
    run_eval(args.symbol, args.data_dir)
    return 0


if __name__ == "__main__":
    sys.exit(main())
