# FundSage：多智能体基金投研系统

> 一个模拟基金公司投研决策流程的多智能体系统：12 个专业 AI 智能体（分析师 → 多空研究员辩论 → 风控 → 投研顾问 → 组合经理）多轮协作，对国内 ETF / 公募基金输出结构化投资评级（Buy / Overweight / Hold / Underweight / Sell）。

---

## 项目定位

本项目基于开源框架 [TauricResearch/TradingAgents](https://github.com/TauricResearch/TradingAgents)（Apache-2.0）进行**二次开发**。上游的 12 智能体编排、辩论、多模型适配均为其自带能力；本人的核心工作集中在三块——这也是与上游的本质差异：

| 模块 | 做了什么 | 对应目录 |
|---|---|---|
| **国内数据层** | 上游只有 yfinance / AlphaVantage / FRED 等海外源，拿不到国内基金数据；接入 akshare，自建 ETF 行情、公募净值、季报持仓数据层，Parquet + DuckDB 本地缓存、增量更新、质量校验、东财/新浪双源降级 | `tradingagents/dataflows/cn/` |
| **编排重构** | 保留 12 智能体角色，重写轮次收敛判据（连续两轮评级不变即停）、统一工具注册表（超时/重试/结果裁剪）、checkpoint 从 SQLite 迁移到 Postgres、报告发布前加人工审批 | `tradingagents/graph/` |
| **事实校验** | 报告中的量化指标逐条回溯底层数据源做容差比对，统计幻觉率，把「看起来像」的段落改成「查得到」的结论 | `tradingagents/dataflows/cn/fact_checker.py` |

> 只「改提示词」不叫二次开发；数据自己接、编排自己组织、幻觉自己量，才站得住。这就是本项目三条主线的出发点。

## 系统架构

- **分析师团队（4）**：基本面 / 市场 / 新闻 / 情绪分析师，各自产出研究报告。
- **研究员团队（2）**：多头（Bull）与空头（Bear）研究员，基于分析师报告结构化辩论，权衡收益与风险。
- **投研顾问（1）**：综合报告，给出投资站位建议。
- **风控团队（3）+ 组合经理（1）**：进取 / 中性 / 保守辩手多轮讨论风险，组合经理给出最终评级。

## 技术栈

- **编排**：LangGraph（StateGraph、条件路由、checkpoint 断点续跑、interrupt 人工审批）
- **数据**：akshare（国内数据）、yfinance（海外）、Parquet + DuckDB（缓存）、PostgreSQL（集中 checkpoint）
- **LLM**：DeepSeek / Ollama / OpenAI 等多模型适配
- **工程**：typer CLI、pytest、ruff、Docker Compose

## 快速开始

### 本地运行

```bash
pip install -e ".[dev]"
cp .env.example .env      # 配置 LLM provider、模型、API key
python -m cli
```

### Docker 运行

```bash
docker compose up --build
```

## 自研数据层 CLI

```bash
# 拉取并缓存某只 ETF 的数据（增量更新）
python -m tradingagents.dataflows.cn.cli --data-dir fund_data fetch --symbol 510300

# 端到端验收报告（净值曲线 + 前十大持仓 + 质量校验）
python -m tradingagents.dataflows.cn.cli --data-dir fund_data report --symbol 510300
```

## 事实校验 / 幻觉率评测

```bash
python -m tradingagents.dataflows.cn.fact_eval --symbol 510300 --data-dir fund_data
```

输出该标的模拟投研报告的数字引用一致率与幻觉率。

## 测试

```bash
pytest -m unit
```

## 已知边界

- 仅覆盖国内 ETF / 公募基金的**日频**数据，不含实盘交易与分钟级行情。
- 12 个智能体的角色分工沿用上游设计，本人改动集中在**数据、编排、事实校验**三块。

## 免责声明

本项目仅用于学习与研究，不构成任何金融、投资或交易建议。基金投资有风险，评级结果受模型、数据质量、温度等多种因素影响，不具备确定性。

## 致谢与来源

本项目基于 [TauricResearch/TradingAgents](https://github.com/TauricResearch/TradingAgents)（Apache-2.0 License）二次开发。上游的完整使用文档见 [UPSTREAM.md](./UPSTREAM.md)，完整变更记录见 [CHANGELOG.md](./CHANGELOG.md)。
