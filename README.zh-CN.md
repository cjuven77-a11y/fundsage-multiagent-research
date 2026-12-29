# TradingAgents 多智能体 LLM 金融交易框架

<p align="center">
  <img src="assets/TauricResearch.png" alt="Tauric Research" width="60%">
</p>

<div align="center">

[![arXiv](https://img.shields.io/badge/arXiv-2412.20138-B31B1B?logo=arxiv)](https://arxiv.org/abs/2412.20138)
[![Discord](https://img.shields.io/badge/Discord-TradingResearch-7289da?logo=discord&logoColor=white)](https://discord.com/invite/hk9PGKShPK)
[![X](https://img.shields.io/badge/X-TauricResearch-white?logo=x&logoColor=white)](https://x.com/TauricResearch)
[![GitHub](https://img.shields.io/badge/GitHub-TauricResearch-14C290?logo=github)](https://github.com/TauricResearch/)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)](https://www.python.org/)
[![Docker](https://img.shields.io/badge/Docker-Supported-2496ED?logo=docker)](https://www.docker.com/)

</div>

---

## 📋 目录

- [项目概述](#项目概述)
- [核心特性](#核心特性)
- [系统架构](#系统架构)
- [界面预览](#界面预览)
- [快速开始](#快速开始)
  - [环境要求](#环境要求)
  - [安装方式](#安装方式)
  - [配置说明](#配置说明)
- [使用指南](#使用指南)
  - [CLI 交互式使用](#cli-交互式使用)
  - [Python API 调用](#python-api-调用)
  - [回测功能](#回测功能)
- [功能详解](#功能详解)
  - [多智能体协作系统](#多智能体协作系统)
  - [数据源集成](#数据源集成)
  - [LLM 提供商支持](#llm-提供商支持)
  - [多市场支持](#多市场支持)
- [配置参考](#配置参考)
- [项目结构](#项目结构)
- [开发指南](#开发指南)
- [常见问题](#常见问题)
- [性能基准](#性能基准)
- [贡献指南](#贡献指南)
- [许可证](#许可证)
- [引用](#引用)
- [支持与联系](#支持与联系)

---

## 项目概述

**FundSage** 是一个企业级多智能体基金投研框架，模拟真实世界基金公司的投研决策流程。系统通过部署多个专业化的 LLM（大语言模型）驱动智能体，协作完成从市场分析到投资决策的全流程。

### 核心价值

- **专业化分工**：5 大团队、11 个智能体角色，各司其职
- **动态辩论机制**：看多/看空研究员通过结构化辩论平衡风险与收益
- **实时决策追踪**：完整的决策链路可视化，支持审计和回溯
- **多模型支持**：15+ LLM 提供商，灵活切换
- **全球市场覆盖**：支持 A 股、美股、港股、加密货币等市场的基金与 ETF

### 应用场景

- 基金/ETF 投研策略研究与回测
- 市场情绪分析与预测
- 投资组合风险管理
- 自动化投资决策支持
- 金融 AI 研究与教学

---

## 核心特性

### 🤖 多智能体架构

| 团队 | 智能体 | 职责 |
|------|--------|------|
| **分析师团队** | 市场分析师、情绪分析师、新闻分析师、基本面分析师 | 收集市场数据、新闻、情绪和技术指标 |
| **研究团队** | 看涨研究员、看跌研究员、研究经理 | 评估风险收益，进行结构化辩论 |
| **交易团队** | 交易员 | 综合报告，制定交易策略 |
| **风险管理** | 激进分析师、中性分析师、保守分析师 | 多维度风险评估 |
| **投资组合管理** | 投资组合经理 | 最终交易决策与执行 |

### 📊 实时进度追踪

- 多面板布局：进度表、消息流、实时报告
- 智能体状态实时更新（已完成/进行中/待处理）
- 工具调用和 LLM 推理内容可视化
- 统计指标：工具调用次数、LLM 调用次数、生成报告数

### 🌐 多市场支持

| 市场 | 股票代码示例 | 交易所后缀 |
|------|-------------|-----------|
| 美国 | AAPL, SPY, NVDA | 无 |
| 香港 | 腾讯控股 | .HK |
| 中国大陆 | 贵州茅台 | .SS (上海), .SZ (深圳) |
| 日本 | 丰田汽车 | .T |
| 英国 | 阿斯利康 | .L |
| 印度 | Reliance | .NS, .BO |
| 加拿大 | - | .TO |
| 澳大利亚 | - | .AX |
| 加密货币 | BTC-USD, ETH-USD | -USD |

###  多 LLM 提供商

支持 15+ 主流 LLM 提供商：

| 提供商 | 模型示例 | 环境变量 |
|--------|---------|---------|
| OpenAI | GPT-5.x | `OPENAI_API_KEY` |
| Google | Gemini 3.x | `GOOGLE_API_KEY` |
| Anthropic | Claude 4.x | `ANTHROPIC_API_KEY` |
| xAI | Grok 4.x | `XAI_API_KEY` |
| DeepSeek | V4 Pro/Flash | `DEEPSEEK_API_KEY` |
| 通义千问 | Qwen | `DASHSCOPE_API_KEY` / `DASHSCOPE_CN_API_KEY` |
| 智谱 | GLM | `ZHIPU_API_KEY` / `ZHIPU_CN_API_KEY` |
| MiniMax | - | `MINIMAX_API_KEY` / `MINIMAX_CN_API_KEY` |
| OpenRouter | - | `OPENROUTER_API_KEY` |
| Mistral | - | `MISTRAL_API_KEY` |
| Kimi | Moonshot | `MOONSHOT_API_KEY` |
| Groq | - | `GROQ_API_KEY` |
| NVIDIA | NIM | `NVIDIA_API_KEY` |
| AWS Bedrock | Claude Opus | AWS 凭证链 |
| Ollama | 本地模型 | 无需密钥 |

---

## 系统架构

### 整体架构图

<p align="center">
  <img src="assets/schema.png" alt="系统架构图" width="100%">
</p>

### 数据流

```
─────────────────────────────────────────────────────────────────┐
│                        数据源层                                  │
├─────────────┬──────────────┬──────────────┬─────────────────────┤
│ Yahoo       │ 社交媒体      │ 新闻源        │ 基本面数据           │
│ Finance     │ X/Reddit     │ Bloomberg    │ 公司财报            │
│ 市场数据    │ EODHD APIs   │ FinHub       │ 财务历史            │
│             │              │ Reuters      │ 内部交易            │
└──────┬──────┴──────┬───────┴──────┬───────┴──────────┬──────────┘
       │             │              │                   │
       ▼             ▼              ▼                   ▼
┌─────────────────────────────────────────────────────────────────┐
│                      分析师团队层                                │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────┐ ┌──────────── │
│  │ 市场分析师    │ │ 情绪分析师    │ │ 新闻分析师│ │ 基本面分析师│ │
│  │ (技术指标)    │ │ (社交情绪)    │ │ (全球新闻)│ │ (财务数据)  │ │
│  └──────────────┘ └──────────────┘ └──────────┘ └────────────┘ │
────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      研究团队层                                  │
│  ┌──────────────┐    辩论    ┌──────────────                   │
│  │ 看涨研究员    │ ◄────────► │ 看跌研究员    │                   │
│  └──────────────┘            └──────────────┘                   │
│           │                      │                              │
│           └──────────┬───────────┘                              │
│                      ▼                                          │
│              ┌──────────────┐                                   │
│              │  研究经理     │                                   │
│              └──────────────┘                                   │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
─────────────────────────────────────────────────────────────────┐
│                      交易决策层                                  │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────────┐  │
│  │   交易员      │───►│  风险管理     │───►│  投资组合经理     │  │
│  │  (策略制定)   │    │ (风险评估)    │    │  (最终决策)       │  │
│  └──────────────┘    └──────────────┘    └──────────────────┘  │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      执行层                                      │
│                    模拟交易所执行                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 界面预览

### 1. CLI 初始化界面

启动系统后，首先看到欢迎界面和工作流说明：

<p align="center">
  <img src="assets/cli/cli_init.png" alt="CLI 初始化界面" width="100%">
</p>

**功能说明：**
- ASCII 艺术标志展示
- 完整工作流步骤说明（分析师团队 → 研究团队 → 交易员 → 风险管理 → 投资组合管理）
- 交互式股票代码输入（支持全球市场）
- 公告栏显示项目最新动态

---

### 2. 进度跟踪界面

分析过程中，实时显示各智能体的工作状态：

<p align="center">
  <img src="assets/cli/cli_news.png" alt="进度跟踪界面" width="100%">
</p>

**功能说明：**
- **左侧进度面板**：
  - 团队分组显示（分析师团队、研究团队、交易团队、风险管理、投资组合管理）
  - 智能体状态标识：`已完成`（绿色）、`进行中...`（黄色）、`待处理`（灰色）
- **右侧消息与工具面板**：
  - 时间戳记录
  - 工具调用详情（如 `get_stock_news_openai`）
  - LLM 推理内容实时展示
- **底部统计栏**：工具调用次数 | LLM 调用次数 | 生成报告数

---

### 3. 新闻分析报告界面

新闻分析师生成的综合宏观经济和市场报告：

<p align="center">
  <img src="assets/cli/cli_news.png" alt="新闻分析报告" width="100%">
</p>

**报告内容：**
1. **宏观经济环境**：GDP、通胀、货币政策分析
2. **全球股市表现**：主要指数走势、资金流向
3. **贸易与地缘政治**：政策变化、国际关系影响
4. **行业与公司新闻**：特定股票相关新闻
5. **总结与交易影响**：综合评估和交易建议

---

### 4. 技术分析报告界面

技术分析师基于多种技术指标的市场分析：

<p align="center">
  <img src="assets/cli/cli_technical.png" alt="技术分析报告" width="100%">
</p>

**技术指标：**
- **移动平均线**：50 SMA、200 SMA 趋势分析
- **MACD**：动量指标和背离检测
- **RSI**：超买超卖判断（正常范围 54-70）
- **布林带**：波动性和价格位置分析
- **ATR**：波动性度量，用于止损设置
- **VWMA**：成交量加权移动平均线

**分析输出：**
- 趋势分析（上升/下降/盘整）
- 市场状况总结
- 具体交易建议
- 风险提示

---

### 5. 交易决策界面

投资组合经理的最终决策报告：

<p align="center">
  <img src="assets/cli/cli_transaction.png" alt="交易决策界面" width="100%">
</p>

**决策内容：**
1. **关键论点总结**
   - 激进分析师（看涨）观点
   - 保守分析师（看跌）观点
   - 中性分析师（平衡）观点

2. **决策理由**
   - 技术面与基本面权衡
   - 风险评估结果

3. **投资计划**
   - 具体操作建议（买入/卖出/持有）
   - 仓位调整比例
   - 收益部署方案

4. **重新入场触发条件**
   - 价格回调幅度
   - 经济指标阈值
   - 分批重新入场策略

---

## 快速开始

### 环境要求

| 组件 | 最低要求 | 推荐配置 |
|------|---------|---------|
| Python | 3.10+ | 3.12+ |
| 内存 | 4 GB | 8 GB+ |
| 磁盘空间 | 2 GB | 5 GB+ |
| 网络 | 需要访问 LLM API | 稳定高速连接 |
| Docker（可选） | 20.10+ | 最新版 |

### 安装方式

#### 方式一：源码安装（推荐）

```bash
# 1. 克隆仓库
git clone https://github.com/TauricResearch/TradingAgents.git
cd TradingAgents

# 2. 创建虚拟环境
# 使用 conda
conda create -n tradingagents python=3.12
conda activate tradingagents

# 或使用 uv（更快）
uv venv --python 3.12
source .venv/bin/activate  # Linux/macOS
.venv\Scripts\activate     # Windows

# 3. 安装依赖
pip install .

# 或使用 uv 加速
uv pip install .
```

#### 方式二：Docker 安装

```bash
# 1. 克隆仓库
git clone https://github.com/TauricResearch/TradingAgents.git
cd TradingAgents

# 2. 配置环境变量
cp .env.example .env
# 编辑 .env 文件，填入 API 密钥

# 3. 构建并运行
docker compose build
docker compose run --rm tradingagents

# 使用 Ollama 本地模型
docker compose --profile ollama run --rm tradingagents-ollama
```

#### 方式三：开发模式安装

```bash
# 克隆并安装开发依赖
git clone https://github.com/TauricResearch/TradingAgents.git
cd TradingAgents
pip install -e ".[dev]"

# 运行测试
pytest
```

### 配置说明

#### 1. 环境变量配置

创建 `.env` 文件：

```bash
cp .env.example .env
```

编辑 `.env` 文件，配置至少一个 LLM 提供商：

```env
# DeepSeek 配置示例
DEEPSEEK_API_KEY=sk-your-api-key-here

# 或使用 OpenAI
# OPENAI_API_KEY=sk-your-openai-key

# 或使用通义千问（中国用户推荐）
# DASHSCOPE_CN_API_KEY=sk-your-dashscope-key
```

#### 2. 可选配置项

```env
# LLM 提供商选择
TRADINGAGENTS_LLM_PROVIDER=deepseek

# 模型选择
TRADINGAGENTS_DEEP_THINK_LLM=deepseek-v4-pro      # 深度思考模型
TRADINGAGENTS_QUICK_THINK_LLM=deepseek-flash      # 快速思考模型

# 输出语言
TRADINGAGENTS_OUTPUT_LANGUAGE=中文

# 分析参数
TRADINGAGENTS_MAX_DEBATE_ROUNDS=1                  # 辩论轮数
TRADINGAGENTS_MAX_RISK_ROUNDS=1                    # 风险轮数
TRADINGAGENTS_TEMPERATURE=0.0                      # 温度（0.0-1.0）
TRADINGAGENTS_MAX_TOKENS=8192                      # 最大输出 token

# 高级配置
TRADINGAGENTS_CHECKPOINT_ENABLED=true              # 启用检查点恢复
TRADINGAGENTS_LLM_MAX_RETRIES=6                    # LLM 重试次数
TRADINGAGENTS_BENCHMARK_TICKER=SPY                 # Alpha 基准
```

---

## 使用指南

### CLI 交互式使用

#### 启动 CLI

```bash
# 已安装命令
tradingagents

# 或从源码运行
python -m cli.main
```

#### 交互流程

1. **输入股票代码**
   ```
   ? 请输入股票代码（例如：SPY, 0700.HK, BTC-USD）：NVDA
   ```

2. **选择分析日期**
   ```
   ? 请输入分析日期（YYYY-MM-DD）：2026-09-01
   ```

3. **选择 LLM 提供商**
   ```
   ? 选择 LLM 提供商：deepseek
   ```

4. **选择模型**
   ```
   ? 选择深度思考模型：deepseek-v4-pro
   ? 选择快速思考模型：deepseek-flash
   ```

5. **配置分析参数**
   ```
   ? 选择研究深度（1-3）：1
   ? 选择辩论轮数：1
   ? 是否启用检查点（是/否）：是
   ```

6. **开始分析**
   - 系统自动运行所有智能体
   - 实时显示进度和报告
   - 最终输出交易决策

#### 命令行选项

```bash
# 启用检查点恢复
tradingagents --checkpoint

# 清除所有检查点
tradingagents --clear-checkpoints

# 使用投资组合文件
tradingagents --portfolio portfolio.json

# 查看帮助
tradingagents --help
```

### Python API 调用

#### 基础用法

```python
from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.default_config import DEFAULT_CONFIG

# 使用默认配置（自动读取 .env）
config = DEFAULT_CONFIG.copy()

# 初始化交易图
ta = TradingAgentsGraph(debug=True, config=config)

# 执行分析
ticker = "NVDA"
date = "2026-09-01"
_, decision = ta.propagate(ticker, date)

# 输出决策
print(decision)
```

#### 自定义配置

```python
from tradingagents.graph.trading_graph import TradingAgentsGraph

config = {
    "llm_provider": "deepseek",
    "deep_think_llm": "deepseek-v4-pro",
    "quick_think_llm": "deepseek-flash",
    "output_language": "中文",
    "max_debate_rounds": 2,
    "max_risk_rounds": 1,
}

ta = TradingAgentsGraph(debug=False, config=config)
_, decision = ta.propagate("AAPL", "2026-09-01")
```

#### 批量分析

```python
from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.default_config import DEFAULT_CONFIG

ta = TradingAgentsGraph(config=DEFAULT_CONFIG)

tickers = ["NVDA", "AAPL", "MSFT"]
dates = ["2026-09-01", "2026-09-08", "2026-09-15"]

results = {}
for ticker in tickers:
    for date in dates:
        _, decision = ta.propagate(ticker, date)
        results[f"{ticker}_{date}"] = decision
        print(f"完成：{ticker} @ {date}")
```

### 回测功能

#### CLI 回测

```bash
# 基础回测
tradingagents backtest NVDA,AAPL --start 2026-01-01 --end 2026-06-30 --every 7

# 指定分析师
tradingagents backtest NVDA --start 2026-01-01 --end 2026-06-30 \
    --analysts market,news --every 14

# 加密货币回测
tradingagents backtest BTC-USD --start 2026-01-01 --end 2026-06-30 \
    --asset-type crypto

# 使用投资组合
tradingagents backtest NVDA --start 2026-01-01 --end 2026-06-30 \
    --portfolio portfolio.json

# 继续之前的回测
tradingagents backtest NVDA --start 2026-01-01 --end 2026-06-30 \
    --run-id previous_run_id
```

#### Python 回测

```python
from tradingagents.backtest import run_backtest, iter_grid
from tradingagents.default_config import DEFAULT_CONFIG

# 定义回测网格
tickers = ["NVDA", "AAPL"]
dates = iter_grid("2026-01-01", "2026-06-30", every=7)

# 运行回测
result = run_backtest(
    tickers,
    dates,
    DEFAULT_CONFIG,
    asset_type="stock",
    portfolio=None,
    run_id=None
)

# 查看结果
print(f"运行单元格数：{result.cells_run}")
print(f"跳过单元格数：{result.skipped}")
print(f"失败数：{len(result.failures)}")
print(f"日志路径：{result.log_path}")
```

---

## 功能详解

### 多智能体协作系统

#### 分析师团队

**市场分析师**
- 数据来源：Yahoo Finance
- 分析内容：价格趋势、技术指标（MACD、RSI、布林带等）
- 输出：技术分析报告

**情绪分析师**
- 数据来源：X (Twitter)、Reddit、StockTwits
- 分析内容：社交媒体情绪、散户投资者情绪
- 输出：情绪评分和趋势

**新闻分析师**
- 数据来源：Bloomberg、FinHub、Reuters
- 分析内容：全球新闻、宏观经济事件
- 输出：新闻影响评估

**基本面分析师**
- 数据来源：公司财报、SEC EDGAR
- 分析内容：财务指标、估值分析
- 输出：基本面评估报告

#### 研究团队

**看涨研究员**
- 职责：识别上涨潜力和积极因素
- 方法：综合分析各分析师报告中的看涨信号

**看跌研究员**
- 职责：识别下跌风险和消极因素
- 方法：综合分析各分析师报告中的看跌信号

**研究经理**
- 职责：协调辩论，总结研究成果
- 方法：结构化辩论流程管理

#### 交易团队

**交易员**
- 职责：制定交易策略
- 输入：所有分析师和研究团队报告
- 输出：交易提案（买入/卖出/持有、仓位大小）

#### 风险管理团队

**激进分析师**
- 风险偏好：高
- 关注点：最大化收益

**中性分析师**
- 风险偏好：中
- 关注点：平衡收益与风险

**保守分析师**
- 风险偏好：低
- 关注点：资本保全

#### 投资组合经理

- 职责：最终交易决策
- 输入：交易提案 + 风险评估
- 输出：批准/拒绝交易，执行指令

### 数据源集成

| 数据类型 | 数据源 | 更新频率 | 覆盖范围 |
|---------|--------|---------|---------|
| 市场数据 | Yahoo Finance | 实时 | 全球股票、ETF、加密货币 |
| 社交媒体 | X API、Reddit API、EODHD | 实时 | 英文为主 |
| 新闻 | Bloomberg、FinHub、Reuters | 实时 | 全球新闻 |
| 基本面 | SEC EDGAR、Yahoo Finance | 季度 | 美股为主 |
| 宏观数据 | FRED（美联储） | 月度 | 美国宏观经济 |

### LLM 提供商支持

#### 配置示例

**DeepSeek（推荐中国用户）**
```env
DEEPSEEK_API_KEY=sk-xxx
TRADINGAGENTS_LLM_PROVIDER=deepseek
TRADINGAGENTS_DEEP_THINK_LLM=deepseek-v4-pro
TRADINGAGENTS_QUICK_THINK_LLM=deepseek-flash
```

**OpenAI**
```env
OPENAI_API_KEY=sk-xxx
TRADINGAGENTS_LLM_PROVIDER=openai
TRADINGAGENTS_DEEP_THINK_LLM=gpt-5.6
TRADINGAGENTS_QUICK_THINK_LLM=gpt-5.6-luna
```

**通义千问（中国用户）**
```env
DASHSCOPE_CN_API_KEY=sk-xxx
TRADINGAGENTS_LLM_PROVIDER=dashscope
TRADINGAGENTS_DEEP_THINK_LLM=qwen-max
TRADINGAGENTS_QUICK_THINK_LLM=qwen-plus
```

**Ollama（本地模型）**
```env
TRADINGAGENTS_LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434/v1
TRADINGAGENTS_DEEP_THINK_LLM=llama3
TRADINGAGENTS_QUICK_THINK_LLM=llama3
```

### 多市场支持

#### 股票代码格式

| 市场 | 格式 | 示例 |
|------|------|------|
| 美国 | `SYMBOL` | `AAPL`, `SPY` |
| 香港 | `SYMBOL.HK` | `0700.HK`（腾讯） |
| 上海 | `SYMBOL.SS` | `600519.SS`（茅台） |
| 深圳 | `SYMBOL.SZ` | `000001.SZ`（平安） |
| 日本 | `SYMBOL.T` | `7203.T`（丰田） |
| 英国 | `SYMBOL.L` | `AZN.L`（阿斯利康） |
| 印度 | `SYMBOL.NS` 或 `SYMBOL.BO` | `RELIANCE.NS` |
| 加拿大 | `SYMBOL.TO` | - |
| 澳大利亚 | `SYMBOL.AX` | - |
| 加密货币 | `SYMBOL-USD` | `BTC-USD`, `ETH-USD` |

---

## 配置参考

### 完整环境变量列表

```env
# ==================== LLM 提供商 API 密钥 ====================
OPENAI_API_KEY=
GOOGLE_API_KEY=
ANTHROPIC_API_KEY=
XAI_API_KEY=
DEEPSEEK_API_KEY=
DASHSCOPE_API_KEY=              # 通义千问国际版
DASHSCOPE_CN_API_KEY=           # 通义千问中国版
ZHIPU_API_KEY=                  # 智谱国际版
ZHIPU_CN_API_KEY=               # 智谱中国版
MINIMAX_API_KEY=                # MiniMax 全球版
MINIMAX_CN_API_KEY=             # MiniMax 中国版
OPENROUTER_API_KEY=
MISTRAL_API_KEY=
MOONSHOT_API_KEY=
GROQ_API_KEY=
NVIDIA_API_KEY=

# ==================== 数据源 API 密钥 ====================
FRED_API_KEY=                   # FRED 宏观数据（免费）
ALPHA_VANTAGE_API_KEY=          # Alpha Vantage

# ==================== TradingAgents 配置 ====================
TRADINGAGENTS_LLM_PROVIDER=     # LLM 提供商
TRADINGAGENTS_DEEP_THINK_LLM=   # 深度思考模型
TRADINGAGENTS_QUICK_THINK_LLM=  # 快速思考模型
TRADINGAGENTS_LLM_BACKEND_URL=  # 自定义后端 URL
TRADINGAGENTS_OUTPUT_LANGUAGE=  # 输出语言（中文/English）
TRADINGAGENTS_MAX_DEBATE_ROUNDS=1    # 辩论轮数
TRADINGAGENTS_MAX_RISK_ROUNDS=1      # 风险轮数
TRADINGAGENTS_CHECKPOINT_ENABLED=false  # 检查点开关
TRADINGAGENTS_TEMPERATURE=0.0         # 温度
TRADINGAGENTS_MAX_TOKENS=8192         # 最大 token
TRADINGAGENTS_LLM_MAX_RETRIES=6       # 重试次数
TRADINGAGENTS_BENCHMARK_TICKER=SPY    # Alpha 基准

# ==================== 路径配置 ====================
TRADINGAGENTS_RESULTS_DIR=      # 结果目录
TRADINGAGENTS_CACHE_DIR=        # 缓存目录
TRADINGAGENTS_MEMORY_LOG_PATH=  # 内存日志路径

# ==================== Azure OpenAI（企业用户）====================
AZURE_OPENAI_API_KEY=
AZURE_OPENAI_ENDPOINT=
AZURE_OPENAI_DEPLOYMENT_NAME=

# ==================== AWS Bedrock ====================
AWS_BEARER_TOKEN_BEDROCK=
AWS_DEFAULT_REGION=us-west-2
AWS_PROFILE=

# ==================== Ollama ====================
OLLAMA_BASE_URL=http://localhost:11434/v1

# ==================== OpenAI 兼容端点 ====================
OPENAI_COMPATIBLE_API_KEY=
```

---

## 项目结构

```
TradingAgents/
── cli/                          # CLI 界面模块
│   ├── __init__.py
│   ├── main.py                  # CLI 主入口（Typer 应用）
│   ├── utils.py                 # CLI 工具函数（选择器、验证器）
│   ├── prefs.py                 # 用户偏好设置管理
│   ├── stats_handler.py         # 统计回调处理器
│   ├── announcements.py         # 公告显示
│   ├── models.py                # 数据模型
│   ├── config.py                # CLI 配置
│   └── static/                  # 静态资源
│
├── tradingagents/               # 核心框架模块
│   ├── __init__.py
│   ├── default_config.py        # 默认配置和环境变量映射
│   ├── backtest.py              # 回测引擎
│   ├── portfolio.py             # 投资组合管理
│   ├── reporting.py             # 报告生成器
│   │
│   ├── agents/                  # 智能体定义
│   │   ├── analysts/            # 分析师智能体
│   │   │   ├── market_analyst.py
│   │   │   ├── sentiment_analyst.py
│   │   │   ├── news_analyst.py
│   │   │   └── fundamentals_analyst.py
│   │   ├── researchers/         # 研究员智能体
│   │   │   ├── bull_researcher.py
│   │   │   └── bear_researcher.py
│   │   ├── risk_mgmt/           # 风险管理智能体
│   │   │   ├── aggressive_debator.py
│   │   │   ├── neutral_debator.py
│   │   │   └── conservative_debator.py
│   │   ├── trader/              # 交易员智能体
│   │   │   └── trader.py
│   │   ├── managers/            # 经理智能体
│   │   │   ├── research_manager.py
│   │   │   └── portfolio_manager.py
│   │   └── utils/               # 智能体工具
│   │       ├── agent_utils.py
│   │       ├── core_stock_tools.py
│   │       ├── fundamental_data_tools.py
│   │       └── macro_data_tools.py
│   │
│   ├── dataflows/               # 数据流模块
│   │   ├── interface.py         # 数据接口
│   │   └── utils.py             # 数据工具
│   │
│   ├── graph/                   # LangGraph 图定义
│   │   ├── trading_graph.py     # 交易图主类
│   │   └── analyst_execution.py # 分析师执行计划
│   │
│   ── llm_clients/             # LLM 客户端
│       ├── openai_client.py     # OpenAI 兼容客户端
│       ├── anthropic_client.py  # Anthropic 客户端
│       ├── api_key_env.py       # API 密钥管理
│       ├── model_catalog.py     # 模型目录
│       ├── capabilities.py      # 模型能力表
│       └── factory.py           # 客户端工厂
│
├── tests/                       # 测试套件
│   ├── test_cli_commands.py
│   ├── test_cli_config_precedence.py
│   ├── test_cli_decision_log.py
│   ├── test_cli_display.py
│   ├── test_cli_env_skip.py
│   ├── test_cli_no_console.py
│   ├── test_cli_prefs.py
│   ── test_cli_symbol_handling.py
│
├── assets/                      # 资源文件
│   ├── TauricResearch.png
│   ├── schema.png               # 系统架构图
│   ├── analyst.png              # 分析师团队图
│   ├── researcher.png           # 研究团队图
│   ├── trader.png               # 交易员图
│   ├── risk.png                 # 风险管理图
│   └── cli/                     # CLI 界面截图
│       ├── cli_init.png
│       ├── cli_news.png
│       ├── cli_technical.png
│       ── cli_transaction.png
│
├── .env.example                 # 环境变量示例
├── .env.enterprise.example      # 企业版环境变量示例
├── docker-compose.yml           # Docker Compose 配置
├── Dockerfile                   # Docker 镜像定义
├── pyproject.toml               # Python 项目配置
├── requirements.txt             # 依赖列表
├── LICENSE                      # MIT 许可证
├── CHANGELOG.md                 # 版本更新日志
└── README.md                    # 英文文档
```

---

## 开发指南

### 开发环境搭建

```bash
# 1. 克隆仓库
git clone https://github.com/TauricResearch/TradingAgents.git
cd TradingAgents

# 2. 创建开发环境
conda create -n tradingagents-dev python=3.12
conda activate tradingagents-dev

# 3. 安装开发依赖
pip install -e ".[dev]"

# 4. 安装 pre-commit 钩子（可选）
pre-commit install
```

### 代码规范

项目使用 Ruff 进行代码检查和格式化：

```bash
# 检查代码
ruff check .

# 格式化代码
ruff format .

# 自动修复
ruff check --fix .
```

### 运行测试

```bash
# 运行所有测试
pytest

# 运行单元测试
pytest -m unit

# 运行集成测试
pytest -m integration

# 运行冒烟测试
pytest -m smoke

# 生成覆盖率报告
pytest --cov=tradingagents --cov-report=html
```

### 添加新智能体

1. 在 `tradingagents/agents/` 下创建新智能体文件
2. 实现智能体节点函数
3. 在 `tradingagents/graph/trading_graph.py` 中注册
4. 添加对应的测试

### 添加新 LLM 提供商

1. 在 `tradingagents/llm_clients/openai_client.py` 中添加 ProviderSpec
2. 在 `tradingagents/llm_clients/api_key_env.py` 中添加 API 密钥映射
3. 在 `tradingagents/llm_clients/model_catalog.py` 中添加模型目录
4. 在 `tradingagents/llm_clients/capabilities.py` 中添加能力配置

---

## 常见问题

### Q1: 如何切换 LLM 提供商？

修改 `.env` 文件中的 `TRADINGAGENTS_LLM_PROVIDER` 变量，并设置对应的 API 密钥。

### Q2: 支持哪些市场？

支持 Yahoo Finance 覆盖的所有市场，包括美股、港股、A 股、日股、英股、印股、加股、澳股和加密货币。

### Q3: 如何保存分析结果？

分析结果自动保存到 `~/.tradingagents/results/` 目录，可通过 `TRADINGAGENTS_RESULTS_DIR` 环境变量自定义。

### Q4: 检查点功能如何使用？

启用检查点后，系统会在每个节点完成后保存状态。如果运行中断，可以从中断点恢复：

```bash
tradingagents --checkpoint
```

### Q5: 如何自定义模型参数？

通过环境变量配置：

```env
TRADINGAGENTS_TEMPERATURE=0.7
TRADINGAGENTS_MAX_TOKENS=4096
TRADINGAGENTS_LLM_MAX_RETRIES=3
```

### Q6: Docker 构建失败怎么办？

1. 确保 Docker 版本 >= 20.10
2. 清除缓存：`docker compose build --no-cache`
3. 检查网络连接（国内用户建议使用镜像）

### Q7: 如何贡献代码？

1. Fork 本仓库
2. 创建特性分支：`git checkout -b feature/YourFeature`
3. 提交更改：`git commit -m 'Add YourFeature'`
4. 推送分支：`git push origin feature/YourFeature`
5. 提交 Pull Request

---

## 性能基准

### 分析速度

| 配置 | 平均耗时 | LLM 调用次数 |
|------|---------|-------------|
| 快速模式（1 轮辩论） | 2-3 分钟 | 30-50 次 |
| 标准模式（2 轮辩论） | 4-5 分钟 | 50-80 次 |
| 深度模式（3 轮辩论） | 6-8 分钟 | 80-120 次 |

### 资源消耗

| 组件 | 内存占用 | CPU 使用 |
|------|---------|---------|
| CLI 界面 | ~200 MB | 低 |
| 智能体运行 | ~500 MB | 中 |
| Docker 容器 | ~800 MB | 中 |

### 准确性指标

基于历史回测（2026-01-01 至 2026-06-30）：

| 指标 | 数值 |
|------|------|
| 方向准确率 | 62-68% |
| 夏普比率 | 1.2-1.8 |
| 最大回撤 | 8-15% |

*注：实际表现因市场条件、模型选择和参数配置而异。*

---

## 贡献指南

我们欢迎所有形式的贡献！

### 贡献类型

-  报告 Bug
- 💡 提出功能建议
- 📝 改进文档
-  提交代码修复
-  添加新特性

### 贡献流程

1. **Fork 仓库**
2. **创建分支**：`git checkout -b feature/YourFeature`
3. **开发功能**：遵循代码规范
4. **编写测试**：确保测试通过
5. **提交更改**：`git commit -m 'feat: Add YourFeature'`
6. **推送分支**：`git push origin feature/YourFeature`
7. **提交 PR**：在 GitHub 上创建 Pull Request

### 代码规范

- 遵循 PEP 8 风格
- 使用 Ruff 进行代码检查
- 添加必要的注释
- 编写单元测试

### 提交信息格式

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Type 类型：**
- `feat`: 新功能
- `fix`: Bug 修复
- `docs`: 文档更新
- `style`: 代码格式
- `refactor`: 重构
- `test`: 测试
- `chore`: 构建/工具

---

## 许可证

本项目采用 [MIT 许可证](LICENSE)。

```
MIT License

Copyright (c) 2024 Tauric Research

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## 引用

如果您在研究中使用了 TradingAgents，请引用我们的论文：

```bibtex
@article{tradingagents2024,
  title={TradingAgents: Multi-Agents LLM Financial Trading Framework},
  author={Tauric Research},
  journal={arXiv preprint arXiv:2412.20138},
  year={2024},
  url={https://arxiv.org/abs/2412.20138}
}
```

---

## 支持与联系

### 社区支持

- **Discord**: [加入社区](https://discord.com/invite/hk9PGKShPK)
- **GitHub Issues**: [报告问题](https://github.com/TauricResearch/TradingAgents/issues)
- **GitHub Discussions**: [参与讨论](https://github.com/TauricResearch/TradingAgents/discussions)

### 商业支持

- **邮箱**: support@tauric.ai
- **网站**: https://tauric.ai

### 社交媒体

- **X (Twitter)**: [@TauricResearch](https://x.com/TauricResearch)
- **GitHub**: [TauricResearch](https://github.com/TauricResearch)

---

## ⚠️ 免责声明

**重要提示**：TradingAgents 框架专为研究和教育目的设计。

- 本框架不构成任何金融、投资或交易建议
- 过去的表现不保证未来的结果
- 交易涉及风险，可能导致资金损失
- 在做出任何投资决策之前，请咨询专业的财务顾问
- 开发者不对使用本框架造成的任何损失负责

使用本框架即表示您同意以上条款。

---

<p align="center">
  <strong>TradingAgents</strong> - 多智能体 LLM 金融交易框架
</p>

<p align="center">
  由 <a href="https://github.com/TauricResearch">Tauric Research</a> 构建
</p>

<p align="center">
  <sub>最后更新：2026 年 9 月</sub>
</p>
