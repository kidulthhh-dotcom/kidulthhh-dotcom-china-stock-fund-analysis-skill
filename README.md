# China Stock Fund Analysis Skill

面向 Codex 的中国股票、基金、组合和普通人量化金融 Skill。它参考 Anthropic `financial-services` 仓库的分层思路，把机构金融工作流改造成一个默认只使用公开、非付费数据源的中国市场研究工具。

一句话介绍：

> 用公开数据、可审计来源和可复现计算，让 Codex 更稳定地分析 A 股、中国相关上市公司、ETF、LOF、QDII、FOF、债券基金、货币基金、个人持仓和简单量化策略。

## 解决什么问题

通用模型做中国股票和基金分析时，常见问题包括：

- 默认套用美国市场逻辑，例如 SEC、EDGAR、10-K、10-Q。
- 倾向使用 Wind、Choice、Bloomberg、FactSet、LSEG、Morningstar Direct、S&P Capital IQ 等付费终端。
- 对基金 NAV、累计净值、分红再投资、持仓披露滞后、风格漂移和基准匹配处理不稳定。
- 能做单只股票/基金分析，但缺少端到端工作流、分类体系、组合风险和量化回测框架。
- 输出像“荐股”，但没有清楚区分事实、计算、假设和判断。

这个 Skill 的边界是：

- 先核验公开来源。
- 再做指标计算、同行比较、组合风险或简单回测。
- 明确数据截止日、口径、复权方式、来源链接和不确定性。
- 输出研究工作底稿，不输出交易指令或个性化投资建议。

## 新版能力

新版参考 Anthropic financial-services 的两层结构，但不引入付费连接器：

### Agent 工作流层

- `Public Market Researcher`：行业/主题研究、产业链、同业集合、想法短名单。
- `A-Share Earnings Reviewer`：年报、季报、公告、业绩预告和重大事项复盘。
- `China Stock Screener`：价值、质量、成长、股息、动量、低波、政策主题等筛选。
- `Fund and ETF Analyst`：公募基金、ETF、LOF、QDII、FOF、债基和货基分析。
- `Portfolio Risk Analyst`：用户持仓、组合集中度、回撤、重仓重叠和再平衡场景。
- `Retail Quant Builder`：用公开数据或用户 CSV/XLSX 做简单可复现的量化筛选/回测。
- `Research Note Publisher`：生成带来源、方法、限制和下一步检查的研究笔记。

### Vertical 能力包层

- `public-data-core`：公开数据源、代码规范、引用、运行日志和数据质量。
- `china-equity-research`：股票、公告、财务、估值、治理和中国市场风险。
- `china-fund-etf-research`：基金/ETF 身份、净值、持仓、基准、费率和流动性。
- `china-market-quant`：筛选、因子、回测、风险指标和交易日志。
- `portfolio-and-wealth`：个人持仓、资产配置、集中度、重仓重叠和场景分析。
- `macro-policy-sector`：宏观、政策、产业链和主题映射。
- `ops-quality-compliance`：来源审计、计算审计、限制说明和非投资建议边界。

## 适用场景

- A 股单公司深度分析和公告/财报事件复盘。
- 中国股票筛选、同业比较、行业横向比较。
- 中国境内公募基金、ETF、LOF、QDII、FOF、债券基金和货币基金分析。
- 基金净值、回撤、波动、持仓、风格漂移、费率和基准匹配分析。
- 个人持仓/观察列表的风险诊断、集中度、重仓重叠和再平衡场景。
- 基于公开数据的简单量化金融：指数定投、ETF 动量、价值/质量/股息筛选、基金风格稳定性检查。
- 研究笔记、投资备忘录、数据核查清单和报告初稿。

## 项目结构

```text
china-stock-fund-analysis/
  SKILL.md
  agents/
    openai.yaml
  references/
    agent-playbooks.md
    vertical-taxonomy.md
    data-sources.md
    china-market-methodology.md
    report-templates.md
  scripts/
    public_cn_market_data.py

examples/
  stock-deep-dive.md
  fund-review.md
  stock-screen.md

ANALYSIS_AND_MIGRATION.md
LICENSE
NOTICE.md
README.md
```

核心文件：

- `china-stock-fund-analysis/SKILL.md`：Skill 主入口，定义触发条件、工作流路由、agent/vertical 分类和输出标准。
- `references/agent-playbooks.md`：端到端工作流 playbook。
- `references/vertical-taxonomy.md`：公共数据金融能力包分类。
- `references/data-sources.md`：公开数据源优先级、不可用源、公开数据连接器地图和交叉核验规则。
- `references/china-market-methodology.md`：中国股票、基金、事件、组合和量化方法论。
- `references/report-templates.md`：股票深度、事件复盘、行业主题、基金 review、组合看板和量化回测模板。
- `scripts/public_cn_market_data.py`：公开数据辅助脚本，AKShare 可用时拉取行情/基金数据，也支持本地 CSV 风险指标计算。
- `ANALYSIS_AND_MIGRATION.md`：对 Anthropic 上游仓库的分析与中国化改造说明。

## 安装

把 `china-stock-fund-analysis/` 文件夹复制到 Codex 的 skills 目录。

Windows PowerShell:

```powershell
Copy-Item -Recurse .\china-stock-fund-analysis "$env:USERPROFILE\.codex\skills\china-stock-fund-analysis"
```

macOS / Linux:

```bash
cp -R ./china-stock-fund-analysis ~/.codex/skills/china-stock-fund-analysis
```

安装后，可以在 Codex 中显式调用：

```text
Use $china-stock-fund-analysis to analyze 600519.SH with public sources.
```

如果 Codex 环境支持自动触发，相关中国股票、基金、组合和量化分析任务也可以自动匹配这个 Skill。

## 使用示例

A 股单公司分析：

```text
用 $china-stock-fund-analysis 分析 300750.SZ，重点看收入增长、毛利率、现金流、估值和主要风险。必须列出公开数据来源和数据截止日。
```

公告/财报复盘：

```text
用 $china-stock-fund-analysis 复盘 600519 最新年报，做事件摘要、核心指标变化、经营驱动、风险和下一步核查清单。
```

中国股票筛选：

```text
用 $china-stock-fund-analysis 筛选 A 股高股息银行股，给出筛选标准、公开数据来源、估值口径、股息可持续性和主要风险。
```

基金 Review：

```text
用 $china-stock-fund-analysis 分析基金 110022，关注净值表现、最大回撤、持仓风格、基金经理稳定性、费用和基准匹配度。
```

普通人量化：

```text
用 $china-stock-fund-analysis 设计一个公开数据可复现的 ETF 动量策略，说明数据源、调仓规则、交易成本、回测指标和过拟合风险。
```

组合风险：

```text
用 $china-stock-fund-analysis 分析我提供的持仓 CSV，检查行业集中度、基金重仓重叠、最大回撤和再平衡场景。
```

## 数据助手脚本

Skill 附带一个可选脚本：

```bash
python china-stock-fund-analysis/scripts/public_cn_market_data.py --help
python china-stock-fund-analysis/scripts/public_cn_market_data.py check
python china-stock-fund-analysis/scripts/public_cn_market_data.py stock-history 600519 --start 20240101 --end 20241231 --adjust qfq --output 600519.csv
python china-stock-fund-analysis/scripts/public_cn_market_data.py stock-info 600519
python china-stock-fund-analysis/scripts/public_cn_market_data.py stock-financial-indicator 600519 --start-year 2020
python china-stock-fund-analysis/scripts/public_cn_market_data.py fund-nav 000001 --output fund_000001_nav.csv
python china-stock-fund-analysis/scripts/public_cn_market_data.py risk-metrics fund_000001_nav.csv --date-col 净值日期 --value-col 单位净值
```

脚本使用 AKShare 作为公开数据接口封装。如果当前环境没有安装 AKShare，会明确提示安装，不会自动切换到任何付费数据源。

安装 AKShare：

```bash
pip install akshare
```

脚本只是便捷工具，不是最终权威来源。正式报告仍应引用公告、定期报告、基金披露文件或公开网页。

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

如果用户明确提供权限、token 或文件，并要求使用，可以作为“用户提供数据”处理，但不能伪装成公开来源。

## 输出标准

一次完整分析通常包含：

- `Scope`：分析对象、代码、市场、区间、币种、单位、数据截止日。
- `Sources`：公开来源链接、访问日期、文件名称。
- `Method`：复权方式、公式、同业样本、基准、假设。
- `Run log`：使用过的来源查询、本地文件、脚本命令和失败来源。
- `Findings`：关键事实、指标变化、驱动因素。
- `Risks`：数据滞后、流动性、会计、监管、集中度、风格漂移、基准不匹配等风险。
- `Next checks`：人工分析师在使用前还应核查的事项。

## 与 Anthropic 原仓库的关系

Anthropic `financial-services` 是面向 Claude Code/Cowork、Managed Agents 和机构金融工作流的参考插件集合，覆盖投行、股票研究、私募、财富管理、基金运营、KYC 等场景。

本项目没有完整复制那套体系，而是借鉴其中两点：

- `Agents`：端到端工作流智能体。
- `Vertical Plugins`：底层可复用技能、命令和数据连接器。

本项目的改造方式：

- 保留：流程化研究、来源核查、估值/同行比较、报告模板、人类复核边界。
- 替换：SEC/EDGAR、10-K/10-Q、美国财富管理税务账户、付费终端连接器。
- 新增：中国股票代码规范、公募基金 NAV/累计净值、持仓披露滞后、A 股市场规则、组合风险、普通人量化金融和公开数据约束。

更多迁移细节见 [ANALYSIS_AND_MIGRATION.md](./ANALYSIS_AND_MIGRATION.md)。

## 验证

```bash
python -m py_compile china-stock-fund-analysis/scripts/public_cn_market_data.py
python china-stock-fund-analysis/scripts/public_cn_market_data.py --help
```

如果安装了 AKShare，还可以运行：

```bash
python china-stock-fund-analysis/scripts/public_cn_market_data.py check
```

## 许可

本项目使用 Apache License 2.0。详见 [LICENSE](./LICENSE)。

## 免责声明

本项目仅用于研究、学习和工作流自动化。任何输出都不构成投资建议、交易建议、法律建议、税务建议、会计建议或个性化金融建议。使用者应自行核验数据、来源、计算过程和适用法规，并在需要时咨询具备资质的专业人士。
