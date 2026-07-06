# China Stock Fund Analysis Skill

面向 Codex 的中国股票与境内基金分析 Skill。它将 Anthropic `financial-services` 仓库中有价值的金融研究流程，改编为适合中国市场、适合 Codex 使用、默认不依赖付费终端或付费墙数据源的轻量 Skill。

一句话介绍：

> 用公开数据和可审计来源，让 Codex 更稳定地分析 A 股、中国相关上市公司、ETF、LOF、QDII、FOF、债券基金、货币基金和境内公募基金。

## 这个 Skill 解决什么问题

通用模型在做中国股票和基金分析时，常见问题包括：

- 把美国市场默认逻辑套到 A 股和中国基金上。
- 默认引用 SEC、EDGAR、10-K、10-Q，而不是巨潮资讯、交易所公告、基金定期报告。
- 倾向使用 Wind、Choice、Bloomberg、FactSet、LSEG、Morningstar Direct、S&P Capital IQ 等付费终端。
- 对基金 NAV、累计净值、分红再投资、持仓披露滞后、风格漂移、基准匹配等问题处理不稳定。
- 输出结论像“荐股”，但没有清楚区分事实、计算、假设和判断。

这个 Skill 给 Codex 一套更清楚的工作边界：

- 先核验公开来源。
- 再做指标计算和同行/基准比较。
- 明确数据截止日、口径、复权方式、来源链接和不确定性。
- 输出研究工作底稿，而不是交易指令或个性化投资建议。

## 适用场景

- A 股公司研究与快速深度分析。
- 中国股票筛选、同行对比、行业横向比较。
- 中国境内公募基金、ETF、LOF、QDII、FOF、债券基金、货币基金分析。
- 基金净值、回撤、波动、持仓、风格漂移、费率与基准匹配度分析。
- 上市公司公告、定期报告、监管信息、重大事项的研究整理。
- 基于公开数据的研究笔记、投资备忘录、风险提示与数据核查清单。

## 项目结构

```text
china-stock-fund-analysis/
  SKILL.md
  agents/
    openai.yaml
  references/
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

- `china-stock-fund-analysis/SKILL.md`：Skill 主入口，定义触发条件、工作流路由和输出标准。
- `references/data-sources.md`：公开数据源优先级、不可用数据源、代码规范和交叉核验规则。
- `references/china-market-methodology.md`：中国股票与基金分析方法论。
- `references/report-templates.md`：股票深度、股票筛选、基金 Review、短评模板。
- `scripts/public_cn_market_data.py`：公开市场数据辅助脚本，使用 AKShare 时不需要付费 token。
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

如果你的 Codex 环境支持自动触发，相关中国股票/基金分析任务也可以自动匹配这个 Skill。

## 使用示例

A 股单公司分析：

```text
用 $china-stock-fund-analysis 分析 300750.SZ，重点看收入增长、毛利率、现金流、估值和主要风险。必须列出公开数据来源和数据截止日。
```

中国股票筛选：

```text
用 $china-stock-fund-analysis 对比中国高股息银行股，给出筛选标准、公开数据来源、估值口径、股息可持续性和主要风险。
```

基金 Review：

```text
用 $china-stock-fund-analysis 分析基金 110022，关注净值表现、最大回撤、持仓风格、基金经理稳定性、费用和基准匹配度。
```

更多示例见 `examples/`。

## 数据助手脚本

Skill 附带一个可选脚本：

```bash
python china-stock-fund-analysis/scripts/public_cn_market_data.py --help
python china-stock-fund-analysis/scripts/public_cn_market_data.py check
python china-stock-fund-analysis/scripts/public_cn_market_data.py stock-history 600519 --start 20240101 --end 20241231 --adjust qfq --output 600519.csv
python china-stock-fund-analysis/scripts/public_cn_market_data.py fund-nav 000001 --output fund_000001_nav.csv
```

脚本使用 AKShare 作为公开数据接口封装。如果当前环境没有安装 AKShare，会明确提示安装，不会自动切换到任何付费数据源。

安装 AKShare：

```bash
pip install akshare
```

注意：脚本只是便捷工具，不是最终权威来源。正式报告仍应引用公告、定期报告、基金披露文件或公开网页。

## 默认允许的数据来源

优先级从高到低：

1. 交易所公告、巨潮资讯、公司投资者关系页面、基金公司公告、监管机构公开页面。
2. 东方财富、新浪财经、腾讯财经等可公开访问的数据页面。
3. AKShare 等公开数据接口封装。
4. 用户主动提供的 CSV、XLSX、PDF、公告、券商导出文件或手工整理材料。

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

- `Scope`：分析对象、证券代码/基金代码、市场、区间、币种、数据截止日。
- `Sources`：公开来源链接、访问日期、文件名称。
- `Method`：复权方式、公式、同行样本、基准、假设。
- `Findings`：关键事实、指标变化、驱动因素。
- `Risks`：数据滞后、流动性、会计、监管、集中度、风格漂移、基准不匹配等风险。
- `Next checks`：人工分析师在使用前还应核查的事项。

## 与 Anthropic 原仓库的关系

Anthropic 的 `financial-services` 是一套面向 Claude Code/Cowork、Managed Agents 和机构金融工作流的参考插件集合，覆盖投行、股票研究、私募、财富管理、基金运营、KYC 等多个场景。

本项目没有完整复刻那套体系，而是抽取其中对研究流程有价值的部分，重新整理为一个适合 Codex 的中国市场 Skill：

- 保留：流程化研究、来源核查、估值/同行比较、报告模板、人工复核边界。
- 替换：SEC/EDGAR、10-K/10-Q、美国财富管理税务账户、付费终端连接器。
- 新增：中国股票代码规范、公募基金 NAV/累计净值、持仓披露滞后、A 股市场规则、基金类型与基准匹配等本地化规则。

更多迁移细节见 [ANALYSIS_AND_MIGRATION.md](./ANALYSIS_AND_MIGRATION.md)。

## 验证

```bash
python china-stock-fund-analysis/scripts/public_cn_market_data.py --help
python -m py_compile china-stock-fund-analysis/scripts/public_cn_market_data.py
```

如果安装了 AKShare，还可以运行：

```bash
python china-stock-fund-analysis/scripts/public_cn_market_data.py check
```

## 许可证

本项目使用 Apache License 2.0。详见 [LICENSE](./LICENSE)。

## 免责声明

本项目仅用于研究、学习和工作流自动化。任何输出都不构成投资建议、交易建议、法律建议、税务建议、会计建议或个性化金融建议。使用者应自行核验数据、来源、计算过程和适用法规，并在需要时咨询具备资质的专业人士。
