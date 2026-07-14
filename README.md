# 中国股票基金分析 Skill

> 面向 Codex 的中国股票、基金、组合与量化研究 Skill。它默认使用公开、可核验、可复现的数据路径，既能支持复杂量化金融研究，也能用投资小白看得懂的语言解释风险、指标和结论边界。

[![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](./LICENSE)
[![Skill](https://img.shields.io/badge/Codex%20Skill-china--stock--fund--analysis-red.svg)](./china-stock-fund-analysis/SKILL.md)

## 一句话介绍

这个项目把 A 股、场内外基金、个人持仓、观察清单、基础量化策略和研究报告流程封装成一个 Codex Skill：先核验公开来源，再做计算与解释，最后输出带来源、方法、限制和下一步核查清单的研究底稿。

它不是“荐股机器人”，而是一个面向中国公开市场的研究工作台。

## 适合谁用

- 投资小白：想看懂股票、基金、ETF、组合风险，不想被一堆黑话淹没。
- 个人投资者：想整理持仓、观察清单、基金组合、再平衡思路和风险暴露。
- 量化爱好者：想用公开数据做可复现筛选、因子检验、TopN 回测和风险指标。
- 研究员/内容创作者：想快速生成有来源、有方法、有边界的研究笔记或投资备忘录。
- Skill 开发者：想参考一个中国金融市场 Skill 的目录、脚本、测试和验证结构。

## 它解决什么痛点

通用模型做中国股票和基金分析时，经常会出现这些问题：

- 默认套用美国市场语境，比如 SEC、EDGAR、10-K、10-Q。
- 倾向假设有 Wind、Choice、iFinD、Bloomberg 等付费终端权限。
- 能解释单个指标，但难以形成端到端工作流。
- 能写观点，但缺少数据来源、计算口径、截止日期和可复核步骤。
- 对基金净值、累计净值、分红再投资、持仓披露滞后、基准错配等中国市场细节处理不稳。
- 对投资小白不友好：只给结论，不解释“这个风险到底意味着什么”。
- 对量化研究不严谨：回测容易忽略未来函数、交易成本、调仓频率、样本外验证和过拟合风险。

本 Skill 的核心边界是：

1. 先确认公开数据来源和可用性。
2. 再做指标、同业比较、组合风险或量化验证。
3. 明确写出数据截止日、复权方式、计算口径、假设和限制。
4. 用“研究底稿”方式输出，不输出交易指令或个性化投资建议。

## 核心能力

### 1. 中国市场公开数据分析

- A 股股票基础信息、历史行情、复权价格、成交量和波动。
- 公募基金、ETF、LOF、QDII、FOF、债券基金、货币基金等净值与基础分析。
- 行业、主题、政策、宏观和产业链研究框架。
- 公告、财报、业绩预告、重大事项与事件复盘。
- 数据源优先级、失败降级和交叉验证规则。

### 2. 复杂量化金融研究

- 策略规则结构化：标的池、调仓频率、排序因子、过滤条件、交易成本、持仓数量。
- 因子与筛选：价值、质量、成长、股息、动量、低波、主题暴露等。
- TopN 组合回测：收益、年化收益、波动率、最大回撤、胜率、换手、交易成本。
- IC / RankIC / ICIR / RankICIR 等因子有效性评估。
- 过拟合、幸存者偏差、未来函数、样本外验证和数据滞后检查。
- 可复现实验记录：输入文件、命令、参数、版本和限制。

### 3. 投资小白解释层

- 把专业术语翻译成普通投资者能理解的语言。
- 给出“这个指标说明什么 / 不说明什么 / 容易误读什么”。
- 对回撤、波动、集中度、估值、流动性、风格漂移等风险做白话解释。
- 用知识卡片解释基金、股票、组合和量化概念。
- 在结论前区分事实、计算、假设、判断和待验证事项。

### 4. 组合与财富管理辅助

- 读取用户持仓 CSV/XLSX 后做组合诊断。
- 分析个股、基金、行业、主题和资产类别集中度。
- 识别基金重仓股重叠、行业拥挤、单一风险暴露。
- 计算组合收益、波动、最大回撤和相关性。
- 生成再平衡场景和情景压力测试。

### 5. 研究报告与交付

- 股票深度研究。
- 财报/公告事件复盘。
- 行业与主题研究。
- 基金 Review。
- 组合风险看板。
- 量化策略研究笔记。
- 每日观察清单与市场简报。
- 带来源、方法、限制、下一步核查清单的 Markdown 研究底稿。

## 四个中文核心模块

本版本把核心能力抽象为四个中文化模块，方便投资者和后续维护者理解。

| 模块 | 解决的问题 | 对应能力 |
| --- | --- | --- |
| 数据底座 | 数据从哪里来、是否公开、能否复核 | 数据契约、公开数据源路由、AKShare/CSV、本地 fixture、来源审计 |
| 量化研究 | 策略是否可复现、回测是否有约束 | 策略规则、TopN 回测、IC/RankIC、交易成本、过拟合检查 |
| 组合风控 | 持仓风险在哪里、是否过度集中 | 集中度、回撤、相关性、基金重仓重叠、情景压力测试 |
| 小白解释 | 让非专业投资者看懂分析结果 | 术语卡片、风险白话解释、结论分层、下一步核查建议 |

## 项目结构

```text
.
├── china-stock-fund-analysis/
│   ├── SKILL.md
│   ├── agents/
│   │   └── openai.yaml
│   ├── assets/
│   │   └── sample-daily-brief.json
│   ├── references/
│   │   ├── agent-playbooks.md
│   │   ├── china-market-methodology.md
│   │   ├── daily-multidimensional-framework.md
│   │   ├── data-sources.md
│   │   ├── investment-report-standard.md
│   │   ├── report-templates.md
│   │   ├── vertical-taxonomy.md
│   │   ├── 数据源注册表.md
│   │   ├── 量化研究方法论.md
│   │   ├── 投资小白解释层.md
│   │   └── 金融知识卡片模型.md
│   ├── scripts/
│   │   ├── cn_finance/
│   │   │   ├── contracts.py
│   │   │   ├── providers.py
│   │   │   ├── quant.py
│   │   │   └── strategy.py
│   │   ├── public_cn_market_data.py
│   │   ├── quant_research.py
│   │   ├── portfolio_analysis.py
│   │   ├── scenario_stress.py
│   │   ├── fundamental_analysis.py
│   │   ├── watchlist_monitor.py
│   │   ├── knowledge_cards.py
│   │   ├── compose_research_note.py
│   │   ├── render_investment_report.py
│   │   └── validate_skill.py
│   └── tests/
├── examples/
├── ANALYSIS_AND_MIGRATION.md
├── LICENSE
├── NOTICE.md
└── README.md
```

## 安装到 Codex

把 `china-stock-fund-analysis/` 文件夹复制到 Codex 的 skills 目录。

Windows PowerShell：

```powershell
Copy-Item -Recurse .\china-stock-fund-analysis "$env:USERPROFILE\.codex\skills\china-stock-fund-analysis"
```

macOS / Linux：

```bash
cp -R ./china-stock-fund-analysis ~/.codex/skills/china-stock-fund-analysis
```

安装后可以显式调用：

```text
使用 $china-stock-fund-analysis 分析 600519.SH，要求列出公开数据来源、数据截止日、主要风险和下一步核查清单。
```

也可以在涉及 A 股、基金、组合、量化策略、中国市场公开数据分析时由 Codex 自动匹配。

## 快速开始

### 分析 A 股公司

```text
使用 $china-stock-fund-analysis 分析 300750.SZ，重点看收入增长、毛利率、现金流、估值、行业竞争和主要风险。必须列出公开数据来源和数据截止日。
```

### 复盘财报或公告

```text
使用 $china-stock-fund-analysis 复盘 600519 最新年报，输出事件摘要、核心指标变化、经营驱动、风险、需要人工继续核查的事项。
```

### 做中国股票筛选

```text
使用 $china-stock-fund-analysis 筛选 A 股高股息银行股，说明筛选标准、公开数据来源、估值口径、股息可持续性和主要风险。
```

### 分析基金或 ETF

```text
使用 $china-stock-fund-analysis 分析基金 110022，关注净值表现、最大回撤、持仓风格、基金经理稳定性、费用、基准匹配度和小白解释。
```

### 设计普通人可理解的量化策略

```text
使用 $china-stock-fund-analysis 设计一个公开数据可复现的 ETF 动量策略，说明数据源、调仓规则、交易成本、回测指标、过拟合风险和适合小白理解的解释。
```

### 检查个人持仓风险

```text
使用 $china-stock-fund-analysis 分析我提供的持仓 CSV，检查行业集中度、基金重仓重叠、最大回撤、相关性和再平衡场景。
```

## 脚本能力

本 Skill 附带一组可选脚本，用于让分析过程更可复现。脚本都在 `china-stock-fund-analysis/scripts/` 下。

### 公开数据助手

```bash
python china-stock-fund-analysis/scripts/public_cn_market_data.py --help
python china-stock-fund-analysis/scripts/public_cn_market_data.py check
python china-stock-fund-analysis/scripts/public_cn_market_data.py stock-history 600519 --start 20240101 --end 20241231 --adjust qfq --output 600519.csv
python china-stock-fund-analysis/scripts/public_cn_market_data.py stock-info 600519
python china-stock-fund-analysis/scripts/public_cn_market_data.py fund-nav 000001 --output fund_000001_nav.csv
python china-stock-fund-analysis/scripts/public_cn_market_data.py risk-metrics fund_000001_nav.csv --date-col 净值日期 --value-col 单位净值
```

默认使用公开数据封装，AKShare 可用时可以拉取行情和基金数据；没有安装 AKShare 时会明确提示，不会自动切到付费数据源。

安装可选数据依赖：

```bash
pip install akshare
```

### 量化研究

```bash
python china-stock-fund-analysis/scripts/quant_research.py --help
```

用于策略契约检查、TopN 回测、因子评估、交易成本和风险指标计算。

### 组合分析

```bash
python china-stock-fund-analysis/scripts/portfolio_analysis.py --help
python china-stock-fund-analysis/scripts/scenario_stress.py --help
```

用于持仓集中度、组合表现、重仓重叠、情景压力测试和再平衡分析。

### 基本面与报告

```bash
python china-stock-fund-analysis/scripts/fundamental_analysis.py --help
python china-stock-fund-analysis/scripts/watchlist_monitor.py --help
python china-stock-fund-analysis/scripts/knowledge_cards.py --help
python china-stock-fund-analysis/scripts/compose_research_note.py --help
python china-stock-fund-analysis/scripts/render_investment_report.py --help
```

用于基本面指标拆解、观察清单监控、知识卡片生成、研究笔记组合和报告渲染。

## 默认允许的数据来源

优先级从高到低：

1. 交易所公告、巨潮资讯、公司投资者关系页面、基金公司公告、监管机构公开页面。
2. 国家统计局、央行、外汇局、海关、部委、交易所统计和行业监管公开数据。
3. 东方财富、新浪财经、腾讯财经等可公开访问的数据页面。
4. AKShare 等公开数据接口封装。
5. 用户主动提供的 CSV、XLSX、PDF、公告、券商导出文件或手工整理材料。

默认不使用：

- Wind
- Choice
- iFinD
- Bloomberg
- FactSet
- LSEG / Refinitiv Workspace
- Morningstar Direct
- S&P Capital IQ
- PitchBook
- 付费研报
- 需要登录、订阅、积分或机构权限的数据

如果用户明确提供文件、权限或 token，可以作为“用户提供数据”处理，但必须标注来源，不能伪装成公开数据。

## 输出标准

一次合格的分析通常包含：

- `范围`：分析对象、代码、市场、区间、币种、单位、数据截止日。
- `来源`：公开来源链接、访问日期、文件名和本地输入。
- `方法`：复权方式、公式、同业样本、基准、假设和参数。
- `运行日志`：使用过的查询、脚本命令、失败来源和替代路径。
- `发现`：关键事实、指标变化、驱动因素。
- `小白解释`：用普通语言解释指标、风险和结论边界。
- `风险`：数据滞后、流动性、会计、监管、集中度、风格漂移、基准不匹配等。
- `下一步核查`：人工分析师或投资者在使用前还应确认的事项。

## 验证

项目内置 Skill 级验证脚本：

```bash
python china-stock-fund-analysis/scripts/validate_skill.py
```

预期输出类似：

```json
{
  "status": "ok",
  "checks": [
    {"name": "compile", "status": "ok"},
    {"name": "strategy_contract", "status": "ok"},
    {"name": "market_data_fixture", "status": "ok"},
    {"name": "quant_workflow", "status": "ok"},
    {"name": "portfolio_summary", "status": "ok"},
    {"name": "scenario_stress", "status": "ok"},
    {"name": "fundamental_attribution", "status": "ok"},
    {"name": "watchlist_to_note", "status": "ok"},
    {"name": "knowledge_cards", "status": "ok"},
    {"name": "handoff_playbook", "status": "ok"},
    {"name": "agent_metadata", "status": "ok"}
  ]
}
```

也可以运行 Python 编译检查：

```bash
python -m compileall -q china-stock-fund-analysis/scripts china-stock-fund-analysis/tests
```

如果安装了测试依赖：

```bash
pip install -e "china-stock-fund-analysis[test]"
pytest china-stock-fund-analysis/tests
```

## 与参考项目的关系

本 Skill 的完善方向参考了两类开源能力：

- A 股数据型 Skill：强调中国市场数据获取、A 股/基金对象、公开数据约束和本地可复现。
- 量化金融型 Skill：强调策略契约、因子检验、组合回测、风险控制和研究流程标准化。

最终目标不是复制某个项目，而是形成一个更适合中文投资者和中国公开市场的 Skill：

- 对投资小白：解释清楚、风险说人话、不过度承诺。
- 对进阶投资者：来源可核、计算可复现、结论可追问。
- 对量化研究者：策略有契约、回测有约束、结果有审计。
- 对 Codex：目录清晰、脚本可跑、测试可验、输出有边界。

## 版本

当前 Skill 版本：`0.13.1`

## 许可证

本项目使用 Apache License 2.0。详见 [LICENSE](./LICENSE)。

## 免责声明

本项目仅用于研究、学习和工作流自动化。任何输出都不构成投资建议、交易建议、法律建议、税务建议、会计建议或个性化金融建议。使用者应自行核验数据、来源、计算过程和适用法规，并在需要时咨询具备资质的专业人士。
