#!/usr/bin/env python3
"""Generate Chinese CLI screenshots using Rich's SVG export."""
import os
import sys
import time
import datetime

from rich import box
from rich.align import Align
from rich.console import Console
from rich.layout import Layout
from rich.markdown import Markdown
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.spinner import Spinner

os.makedirs("/home/appuser/app/assets/cli", exist_ok=True)

# ─── Screenshot 1: Welcome / Init Screen ────────────────────────────────────

def gen_init():
    c = Console(record=True, width=120, color_system="truecolor")

    # Welcome ASCII art substitute
    welcome_art = r"""
  ████████╗██████╗  █████╗  ██████╗██╗██╗    ██╗ █████╗ ████████╗███████╗
  ╚══██╔══╝██╔══██╗██╔══██╗██╔════╝██║██║    ██║██╔══██╗╚══██╔══╝██╔════╝
     ██║   ██████╔╝███████║██║     ██║██║ █╗ ██║███████║   ██║   ███████╗
     ██║   ██╔══██╗██╔══██║██║     ██║██║███╗██║██╔══██║   ██║   ╚════██║
     ██║   ██║  ██║██║  ██║╚██████╗██║╚███╔███╔╝██║  ██║   ██║   ███████║
     ╚═╝   ╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝╚═╝ ╚══╝╚══╝ ╚═╝  ╚═╝   ╚═╝   ╚══════╝
    """

    welcome_content = f"{welcome_art}\n"
    welcome_content += "[bold green]TradingAgents: 多智能体 LLM 金融交易框架 - 命令行界面[/bold green]\n\n"
    welcome_content += "[bold]工作流程步骤:[/bold]\n"
    welcome_content += "I. 分析师团队 → II. 研究团队 → III. 交易员 → IV. 风险管理 → V. 投资组合管理\n\n"
    welcome_content += "[dim]由 Tauric Research 构建[/dim]"

    welcome_box = Panel(
        welcome_content,
        border_style="green",
        padding=(1, 2),
        title="欢迎使用 TradingAgents",
        subtitle="多智能体 LLM 金融交易框架",
    )
    c.print(Align.center(welcome_box))
    c.print()
    c.print()

    # Announcement box
    ann_table = Table(show_header=False, box=None, padding=(0, 2))
    ann_table.add_row("[bold cyan]📢 公告[/bold cyan]")
    ann_table.add_row("[dim]─────────────────────────────────────────[/dim]")
    ann_table.add_row("[green]✓[/green] v0.5.0 已发布 - 支持 15+ LLM 提供商")
    ann_table.add_row("[green]✓[/green] 新增回测功能 - 支持网格回测")
    ann_table.add_row("[green]✓[/green] 支持中文输出 - 设置 TRADINGAGENTS_OUTPUT_LANGUAGE=中文")
    ann_box = Panel(ann_table, border_style="cyan", padding=(1, 2), title="公告栏")
    c.print(Align.center(ann_box))
    c.print()

    # Step boxes
    step1 = Panel(
        "[bold]步骤 1: 股票代码[/bold]\n"
        "[dim]请输入股票代码，附带交易所后缀（例如：SPY, 0700.HK, BTC-USD）[/dim]\n"
        "[dim]默认值: SPY[/dim]",
        border_style="blue",
        padding=(1, 2),
    )
    c.print(step1)
    c.print("[green]✓ LLM 提供商来自环境:[/green] deepseek")
    c.print("[green]✓ 后端 URL:[/green] https://api.deepseek.com")
    c.print("[green]✓ 输出语言来自环境:[/green] Chinese")
    c.print("[green]✓ 思考模型来自环境:[/green] quick=deepseek-flash, deep=deepseek-v4-pro")

    svg = c.export_svg(title="TradingAgents CLI - 初始化界面")
    with open("/home/appuser/app/assets/cli/cli_init.png.svg", "w", encoding="utf-8") as f:
        f.write(svg)
    print("✓ cli_init.png.svg generated")


# ─── Screenshot 2: Progress Tracking (News Analysis) ────────────────────────

def gen_progress():
    c = Console(record=True, width=120, color_system="truecolor")

    layout = Layout()
    layout.split_column(
        Layout(name="header", size=3),
        Layout(name="main"),
        Layout(name="footer", size=3),
    )
    layout["main"].split_column(
        Layout(name="upper", ratio=3), Layout(name="analysis", ratio=5)
    )
    layout["upper"].split_row(
        Layout(name="progress", ratio=2), Layout(name="messages", ratio=3)
    )

    # Header
    layout["header"].update(
        Panel(
            "[bold green]欢迎使用 TradingAgents CLI[/bold green]\n"
            "[dim]© Tauric Research[/dim]",
            title="欢迎使用 TradingAgents",
            border_style="green",
            padding=(1, 2),
            expand=True,
        )
    )

    # Progress table
    progress_table = Table(
        show_header=True,
        header_style="bold magenta",
        show_footer=False,
        box=box.SIMPLE_HEAD,
        padding=(0, 2),
        expand=True,
    )
    progress_table.add_column("团队", style="cyan", justify="center", width=20)
    progress_table.add_column("智能体", style="green", justify="center", width=20)
    progress_table.add_column("状态", style="yellow", justify="center", width=20)

    agent_data = [
        ("分析师团队", "市场分析师", "completed"),
        ("", "情绪分析师", "completed"),
        ("", "新闻分析师", "in_progress"),
        ("", "基本面分析师", "pending"),
        ("研究团队", "看涨研究员", "pending"),
        ("", "看跌研究员", "pending"),
        ("", "研究经理", "pending"),
        ("交易团队", "交易员", "pending"),
        ("风险管理", "激进分析师", "pending"),
        ("", "中性分析师", "pending"),
        ("", "保守分析师", "pending"),
        ("投资组合管理", "投资组合经理", "pending"),
    ]

    status_map = {
        "completed": "[green]completed[/green]",
        "in_progress": "[blue]in_progress[/blue]",
        "pending": "[yellow]pending[/yellow]",
    }

    for team, agent, status in agent_data:
        layout_row_status = status_map[status]
        progress_table.add_row(team, agent, layout_row_status)

    layout["progress"].update(
        Panel(progress_table, title="进度", border_style="cyan", padding=(1, 2))
    )

    # Messages table
    messages_table = Table(
        show_header=True,
        header_style="bold magenta",
        show_footer=False,
        expand=True,
        box=box.MINIMAL,
        show_lines=True,
        padding=(0, 1),
    )
    messages_table.add_column("时间", style="cyan", width=8, justify="center")
    messages_table.add_column("类型", style="green", width=10, justify="center")
    messages_table.add_column("内容", style="white", no_wrap=False, ratio=1)

    msgs = [
        ("14:32:01", "系统", "选定股票代码: NVDA"),
        ("14:32:01", "系统", "分析日期: 2026-09-01"),
        ("14:32:02", "系统", "选定分析师: market, social, news, fundamentals"),
        ("14:32:05", "工具", "get_stock_price_info: symbol=NVDA, ..."),
        ("14:32:15", "数据", "NVDA 当前价格: $175.32, 52周范围: $95.00..."),
        ("14:32:30", "工具", "get_news_on_stock: symbol=NVDA"),
        ("14:32:45", "数据", "NVIDIA 发布新一代 AI 芯片，数据中心收入..."),
        ("14:33:01", "智能体", "新闻分析师正在生成宏观经济报告..."),
        ("14:33:15", "工具", "get_macro_indicators: indicator=gdp..."),
        ("14:33:30", "数据", "美国 Q2 GDP 增长率 3.2%，通胀率..."),
        ("14:33:45", "智能体", "新闻分析师生成报告中..."),
        ("14:34:00", "系统", "LLM 调用次数: 12, 工具调用次数: 8"),
    ]

    for ts, typ, content in msgs:
        messages_table.add_row(ts, typ, Text(content, overflow="fold"))

    layout["messages"].update(
        Panel(
            messages_table,
            title="消息与工具",
            border_style="blue",
            padding=(1, 2),
        )
    )

    # Analysis panel - news report in Chinese
    news_report = """## 新闻分析

### 宏观经济环境
美国 Q2 GDP 增长率达 3.2%，超出市场预期。通胀率回落至 2.8%，美联储暗示可能在下次会议上降息 25 个基点。全球经济增长放缓担忧有所缓解。

### AI 芯片行业动态
NVIDIA 发布新一代 Blackwell Ultra 架构 AI 芯片，性能提升 4 倍。主要云服务商（AWS、Azure、GCP）大幅增加资本支出用于 AI 基础设施建设。

### 公司新闻
- NVIDIA 与多家汽车制造商达成自动驾驶芯片合作协议
- 数据中心收入同比增长 122%，达到 $26.3B
- 分析师上调目标价至 $200

### 地缘政治风险
美国对华芯片出口限制升级，可能影响 NVIDIA 在中国市场的收入。但东南亚和中东市场的增长部分弥补了这一损失。

### 总结
整体新闻面对 NVIDIA 利好，AI 需求持续强劲，但需关注地缘政治风险和估值压力。"""

    layout["analysis"].update(
        Panel(
            Markdown(news_report),
            title="当前报告 - 新闻分析",
            border_style="green",
            padding=(1, 2),
        )
    )

    # Footer
    stats_table = Table(show_header=False, box=None, padding=(0, 2), expand=True)
    stats_table.add_column("Stats", justify="center")
    stats_table.add_row("智能体: 2/11 | LLM: 12 | 工具: 8 | Tokens: 45.2k↑ 12.8k↓ | 报告: 0/7 | ⏱ 02:15")
    layout["footer"].update(Panel(stats_table, border_style="grey50"))

    c = Console(record=True, width=120, color_system="truecolor")

    # Header
    c.print(
        Panel(
            "[bold green]欢迎使用 TradingAgents CLI[/bold green]\n"
            "[dim]© Tauric Research[/dim]",
            title="欢迎使用 TradingAgents",
            border_style="green",
            padding=(1, 2),
        )
    )

    # Progress + Messages side by side using columns
    # (Layout doesn't export well to SVG, so we use Columns or just stack them)

    # Progress table
    c.print()
    c.print("[bold cyan]═══ 进度面板 ═══[/bold cyan]")
    c.print()

    pt = Table(
        show_header=True,
        header_style="bold magenta",
        box=box.SIMPLE_HEAD,
        padding=(0, 2),
    )
    pt.add_column("团队", style="cyan", justify="center", width=18)
    pt.add_column("智能体", style="green", justify="center", width=18)
    pt.add_column("状态", justify="center", width=15)

    for team, agent, status in agent_data:
        if status == "completed":
            s = "[green]✓ 已完成[/green]"
        elif status == "in_progress":
            s = "[yellow]⟳ 进行中...[/yellow]"
        else:
            s = "[dim]○ 待处理[/dim]"
        pt.add_row(team, agent, s)

    c.print(Panel(pt, title="进度", border_style="cyan", padding=(1, 2)))

    # Messages
    c.print()
    c.print("[bold blue]═══ 消息与工具 ═══[/bold blue]")
    c.print()

    mt = Table(
        show_header=True,
        header_style="bold magenta",
        box=box.MINIMAL,
        show_lines=True,
        padding=(0, 1),
    )
    mt.add_column("时间", style="cyan", width=8, justify="center")
    mt.add_column("类型", style="green", width=8, justify="center")
    mt.add_column("内容", style="white", no_wrap=False, ratio=1)

    for ts, typ, content in msgs:
        mt.add_row(ts, typ, content)

    c.print(Panel(mt, title="消息与工具", border_style="blue", padding=(1, 2)))

    # News report
    c.print()
    c.print("[bold green]═══ 新闻分析报告 ═══[/bold green]")
    c.print()
    c.print(Panel(Markdown(news_report), title="新闻分析师 - 当前报告", border_style="green", padding=(1, 2)))

    # Footer stats
    c.print()
    c.print(Panel(
        "智能体: 2/11 | LLM: 12 | 工具: 8 | Tokens: 45.2k↑ 12.8k↓ | 报告: 0/7 | ⏱ 02:15",
        border_style="grey50"
    ))

    svg = c.export_svg(title="TradingAgents CLI - 进度跟踪与新闻分析")
    with open("/home/appuser/app/assets/cli/cli_news.png.svg", "w", encoding="utf-8") as f:
        f.write(svg)
    print("✓ cli_news.png.svg generated")


# ─── Screenshot 3: Technical Analysis Report ────────────────────────────────

def gen_technical():
    c = Console(record=True, width=120, color_system="truecolor")

    c.print(
        Panel(
            "[bold green]欢迎使用 TradingAgents CLI[/bold green]\n"
            "[dim]© Tauric Research[/dim]",
            title="欢迎使用 TradingAgents",
            border_style="green",
            padding=(1, 2),
        )
    )

    # Progress - market analyst completed
    c.print()
    pt = Table(
        show_header=True, header_style="bold magenta",
        box=box.SIMPLE_HEAD, padding=(0, 2),
    )
    pt.add_column("团队", style="cyan", justify="center", width=18)
    pt.add_column("智能体", style="green", justify="center", width=18)
    pt.add_column("状态", justify="center", width=15)

    tech_agents = [
        ("分析师团队", "市场分析师", "completed"),
        ("", "情绪分析师", "completed"),
        ("", "新闻分析师", "completed"),
        ("", "基本面分析师", "completed"),
        ("研究团队", "看涨研究员", "pending"),
        ("", "看跌研究员", "pending"),
        ("", "研究经理", "pending"),
        ("交易团队", "交易员", "pending"),
        ("风险管理", "激进分析师", "pending"),
        ("", "中性分析师", "pending"),
        ("", "保守分析师", "pending"),
        ("投资组合管理", "投资组合经理", "pending"),
    ]

    for team, agent, status in tech_agents:
        if status == "completed":
            s = "[green]✓ 已完成[/green]"
        elif status == "in_progress":
            s = "[yellow]⟳ 进行中...[/yellow]"
        else:
            s = "[dim]○ 待处理[/dim]"
        pt.add_row(team, agent, s)

    c.print(Panel(pt, title="进度", border_style="cyan", padding=(1, 2)))

    # Technical report in Chinese
    tech_report = """## 市场技术分析报告 - NVDA

### 趋势分析
**整体趋势: 强势上涨**

NVDA 当前交易价格 $175.32，处于明确的上升趋势中。短期均线（20日、50日）均位于长期均线（200日）上方，形成典型的多头排列格局。

### 关键技术指标

| 指标 | 数值 | 信号 |
|------|------|------|
| 50日 SMA | $158.42 | 看涨 ✓ |
| 200日 SMA | $128.76 | 看涨 ✓ |
| MACD | +3.82 | 看涨，动能增强 |
| RSI (14) | 62.5 | 中性偏强 |
| 布林带上轨 | $182.15 | 接近但未触及 |
| 布林带下轨 | $161.28 | 支撑位 |
| ATR (14) | $5.23 | 波动性适中 |
| VWMA (20) | $172.88 | 看涨 ✓ |

### 支撑与阻力
- **强阻力位**: $182.15（布林带上轨）
- **次阻力位**: $180.00（心理关口）
- **次支撑位**: $168.50（20日 EMA）
- **强支撑位**: $158.42（50日 SMA）

### MACD 分析
MACD 线位于信号线上方，柱状图持续放大，表明上涨动能正在增强。未检测到明显背离信号。

### RSI 分析
RSI 处于 62.5 的中性偏强区域，尚未进入超买区域（>70），仍有上涨空间。

### 交易量分析
近期交易量较20日均量增加 18%，确认了价格上涨的有效性。机构资金持续流入。

### 交易建议
**建议: 看涨**
- 入场价位: $172-175 区间
- 止损位: $161.00（布林带下轨下方）
- 目标价位: $185-190
- 风险收益比: 约 1:2.5

### 风险提示
1. 接近历史高位，注意回调风险
2. 地缘政治因素可能引发科技股抛售
3. ATR 显示日内波动约 $5，需设置合理止损"""

    c.print()
    c.print(Panel(
        Markdown(tech_report),
        title="市场分析师 - 技术分析报告",
        border_style="green",
        padding=(1, 2),
    ))

    c.print()
    c.print(Panel(
        "智能体: 4/11 | LLM: 28 | 工具: 22 | Tokens: 98.5k↑ 35.2k↓ | 报告: 1/7 | ⏱ 04:32",
        border_style="grey50"
    ))

    svg = c.export_svg(title="TradingAgents CLI - 技术分析报告")
    with open("/home/appuser/app/assets/cli/cli_technical.png.svg", "w", encoding="utf-8") as f:
        f.write(svg)
    print("✓ cli_technical.png.svg generated")


# ─── Screenshot 4: Trading Decision ─────────────────────────────────────────

def gen_decision():
    c = Console(record=True, width=120, color_system="truecolor")

    c.print(
        Panel(
            "[bold green]欢迎使用 TradingAgents CLI[/bold green]\n"
            "[dim]© Tauric Research[/dim]",
            title="欢迎使用 TradingAgents",
            border_style="green",
            padding=(1, 2),
        )
    )

    # Progress - all completed
    c.print()
    pt = Table(
        show_header=True, header_style="bold magenta",
        box=box.SIMPLE_HEAD, padding=(0, 2),
    )
    pt.add_column("团队", style="cyan", justify="center", width=18)
    pt.add_column("智能体", style="green", justify="center", width=18)
    pt.add_column("状态", justify="center", width=15)

    final_agents = [
        ("分析师团队", "市场分析师", "completed"),
        ("", "情绪分析师", "completed"),
        ("", "新闻分析师", "completed"),
        ("", "基本面分析师", "completed"),
        ("研究团队", "看涨研究员", "completed"),
        ("", "看跌研究员", "completed"),
        ("", "研究经理", "completed"),
        ("交易团队", "交易员", "completed"),
        ("风险管理", "激进分析师", "completed"),
        ("", "中性分析师", "completed"),
        ("", "保守分析师", "completed"),
        ("投资组合管理", "投资组合经理", "completed"),
    ]

    for team, agent, status in final_agents:
        s = "[green]✓ 已完成[/green]"
        pt.add_row(team, agent, s)

    c.print(Panel(pt, title="进度 - 全部完成", border_style="cyan", padding=(1, 2)))

    # Final decision report
    decision_report = """## 投资组合经理 - 最终交易决策

### 决策摘要
**股票代码**: NVDA | **日期**: 2026-09-01 | **决策**: 买入

---

### I. 关键论点总结

#### 激进分析师（看涨观点）
NVIDIA 在 AI 芯片市场占据绝对主导地位，Blackwell 架构的成功推出进一步巩固了其技术领先优势。数据中心业务的爆发式增长（同比+122%）远未见顶。建议积极建仓，目标价 $200。

**风险偏好**: 高 | **建议仓位**: 15%

#### 保守分析师（看跌观点）
当前估值偏高（PE 65x），地缘政治风险（对华出口限制）可能影响 10-15% 的潜在收入。AMD、Intel 等竞争对手正在加速追赶。建议谨慎观望，等待回调至 $155 以下再入场。

**风险偏好**: 低 | **建议仓位**: 5%

#### 中性分析师（平衡观点）
基本面强劲但估值需要消化。AI 长期趋势确定，但短期可能面临获利回吐压力。建议分批建仓，先建立 8% 的基础仓位，后续根据走势调整。

**风险偏好**: 中 | **建议仓位**: 8%

---

### II. 决策理由

综合三方观点，投资组合经理做出以下判断：

1. **基本面确认**: 四个分析师团队的报告均确认 NVIDIA 基本面强劲
2. **技术面支持**: 技术指标显示上涨趋势完好，RSI 未超买
3. **风险可控**: 通过仓位管理和止损设置可有效控制下行风险
4. **时机适当**: AI 产业周期仍处于上升阶段

---

### III. 投资计划

| 项目 | 详情 |
|------|------|
| **操作方向** | 买入 |
| **建仓价位** | $172-175 |
| **目标仓位** | 10%（分两批建仓） |
| **第一批** | 6% @ $172-175（立即执行） |
| **第二批** | 4% @ $165-168（如回调） |
| **止损位** | $158（50日均线下方） |
| **目标价** | $190-200（30天） |
| **风险收益比** | 1:2.3 |

---

### IV. 重新入场触发条件

若止损出局，以下条件满足时可考虑重新入场：
1. 价格回调至 $155-158 区间且 RSI < 40
2. 季度财报数据中心收入超预期 10%+
3. 地缘政治风险出现缓和信号
4. 分批重新入场：先 3%，确认后加至目标仓位

---

*此决策由多智能体协作系统自动生成，仅供参考，不构成投资建议。*"""

    c.print()
    c.print(Panel(
        Markdown(decision_report),
        title="投资组合经理 - 最终交易决策",
        border_style="green",
        padding=(1, 2),
    ))

    c.print()
    c.print(Panel(
        "智能体: 11/11 | LLM: 56 | 工具: 38 | Tokens: 185.3k↑ 62.7k↓ | 报告: 7/7 | ⏱ 08:45",
        border_style="grey50"
    ))

    svg = c.export_svg(title="TradingAgents CLI - 交易决策")
    with open("/home/appuser/app/assets/cli/cli_transaction.png.svg", "w", encoding="utf-8") as f:
        f.write(svg)
    print("✓ cli_transaction.png.svg generated")


if __name__ == "__main__":
    print("Generating Chinese CLI screenshots...")
    gen_init()
    gen_progress()
    gen_technical()
    gen_decision()
    print("\nAll SVG screenshots generated in /home/appuser/app/assets/cli/")
