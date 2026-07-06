# Anthropic Financial Services Skill Analysis and China Adaptation

## Scope

This repository began as `anthropics/financial-services`, a broad Claude financial-services plugin collection. The adaptation in this workspace creates a Codex-first skill for China stocks and mainland funds while avoiding paid terminals, paywalled research, and subscription MCP connectors by default.

## Upstream Architecture

The upstream project is not a single skill. It contains:

- Vertical Claude plugins under `plugins/vertical-plugins/`.
- Agent plugins under `plugins/agent-plugins/` that bundle synced copies of vertical skills.
- Managed Agent cookbooks under `managed-agent-cookbooks/`.
- Partner-built plugins for LSEG and S&P Global.
- A Microsoft 365 Claude add-in provisioning toolkit.
- Repository scripts for validation, syncing bundled skills, and managed-agent deployment.

Important upstream assumptions:

- Claude Code/Cowork is the primary runtime.
- Institutional workflow is the target user: investment banking, equity research, private equity, wealth management, fund administration, and finance operations.
- Many workflows assume Excel, PowerPoint, Word, slash commands, and Claude-managed subagents.
- Many data-source examples assume US or global institutional research norms: SEC EDGAR, 10-K/10-Q, Bloomberg, FactSet, S&P/Kensho, LSEG, Morningstar, Daloopa, Aiera, PitchBook, and similar providers.

## Upstream Component Inventory

### Vertical Plugins

The upstream `plugins/vertical-plugins/` directory is the canonical source for domain skills:

| Vertical | Upstream purpose | China adaptation relevance |
| --- | --- | --- |
| `financial-analysis` | Comps, DCF, LBO, 3-statement models, Excel audit, deck QC | Reuse high-level modeling discipline, but replace US filings and paid connectors with China public filings and public data wrappers. |
| `equity-research` | Earnings, initiations, model updates, morning notes, sector reports, thesis/catalyst tracking | Most relevant conceptual source. Needs localization for A-share/H-share disclosure, China GAAP/IFRS caveats, fund/ETF workflows, and public-source constraints. |
| `wealth-management` | Client reviews, financial plans, rebalancing, proposals, tax-loss harvesting | Useful for portfolio/fund reporting ideas, but US account types, IRA/Roth/401k, wash-sale tax assumptions are not suitable defaults for mainland China fund analysis. |
| `investment-banking` | Pitch decks, CIMs, buyer lists, merger models, process letters | Largely outside the requested stock/fund research scope. |
| `private-equity` | Deal sourcing, diligence, IC memos, unit economics, portfolio monitoring | Outside the requested public stock/fund research scope except for general diligence structure. |
| `fund-admin` | NAV tie-out, GL reconciliation, roll-forward, variance commentary | Operational fund accounting, not retail/public fund research. |
| `operations` | KYC parsing and rules | Outside scope. |

### Agent Plugins

`plugins/agent-plugins/` packages end-to-end workflows by bundling copied skills from vertical plugins. These are useful examples of orchestration but are not ideal for Codex skill delivery because:

- They assume named Claude agents and managed handoffs.
- They include broad bundles that can create overlapping triggers.
- They optimize for enterprise workflows, not a compact reusable Codex skill.

### Partner Plugins and MCP Connectors

The partner-built LSEG and S&P Global plugins and the financial-analysis MCP list are explicitly institution/provider-dependent. They are valuable examples of how upstream wires research tooling into premium data, but they conflict with the no-paywall requirement. The adaptation therefore treats them as design references only.

### Commands and Office Workflows

Upstream slash commands such as `/comps`, `/dcf`, `/earnings`, `/screen`, and `/proposal` are Claude plugin affordances. Codex skills do not need those command wrappers; the adapted skill relies on frontmatter triggers and clear workflow routing in `SKILL.md`.

## Strengths Worth Preserving

- Clear workflow decomposition: research, modeling, valuation, charting, report assembly.
- Strong emphasis on source attribution, hyperlinks, and explicit verification.
- Progressive disclosure pattern: keep the skill entry short and load task-specific references only when needed.
- Analyst-style output structures: notes, tables, peer comparisons, valuation summaries, risk sections.
- Human-review framing: outputs are drafts, not final advice or authorized actions.

## Localization Gaps

The upstream repo is not China-ready without material changes:

- Filings: SEC EDGAR, 10-K, 10-Q, and US earnings-call conventions are first-class, while CNINFO, exchange announcements, A-share periodic reports, and fund periodic reports are absent.
- Markets: US market cap buckets, US large/small cap categories, and global institutional peer conventions need replacement with A-share/H-share/B-share/BSE/ETF/LOF/QDII-aware normalization.
- Funds: Upstream wealth-management fund workflows center on US accounts and tax rules rather than mainland public funds, NAV/cumulative NAV, benchmark tracking, portfolio disclosure lag, and China fund categories.
- Data: Bloomberg/FactSet/S&P/LSEG/Morningstar-style sources appear as normal pathways; the requested skill must treat those as optional user-provided data at most.
- Advice boundary: China-facing stock/fund analysis must avoid personalized recommendations unless the user provides suitability context and explicitly asks for suitability framing.
- Language: Upstream is English institutional finance. The adapted skill should answer in Chinese by default when the user asks in Chinese while preserving normalized tickers/codes.

## What Does Not Fit the China/Codex Goal

- Paid or entitlement-based connectors are advertised as core infrastructure.
- China-specific public disclosure sources are not first-class.
- US filing concepts such as 10-K/10-Q and EDGAR appear in core modeling and equity research workflows.
- Several skills are overbuilt for long institutional reports and can be awkward for Codex's lightweight, local-workspace usage.
- Fund workflows focus on US wealth-management account types and tax rules rather than mainland mutual funds, ETFs, LOFs, QDII, FOFs, and public fund disclosures.

## Adaptation Strategy

I did not rewrite hundreds of upstream plugin files. That would create a large, brittle fork while leaving Codex with too many overlapping triggers. Instead, the adaptation adds a compact self-contained Codex skill:

`china-stock-fund-analysis/`

The new skill provides:

- A clear trigger for China A-share, ETF, and mainland mutual fund analysis.
- Public-source rules that prohibit paid/paywalled defaults.
- China-specific stock and fund workflows.
- Data-source hierarchy and cross-check rules.
- China market methodology for valuation, peer comparison, NAV/performance, and fund risk.
- Report templates for stock deep dives, screens, fund reviews, and short notes.
- A small Python helper for public data pulls through AKShare when installed.

## Migration Mapping

| Upstream idea | Adapted replacement |
| --- | --- |
| SEC filings / EDGAR extraction | CNINFO, exchange announcements, company IR, annual/interim/quarterly reports. |
| Bloomberg / FactSet / S&P / LSEG connector default | Public primary sources first; public web pages and AKShare convenience wrapper second. |
| US consensus estimates | Only use public consensus if a public source is cited; otherwise use trailing metrics or explicit scenarios. |
| US equity initiation report pipeline | Proportional A-share stock deep dive, short note, or peer comparison template. |
| US wealth-management rebalancing | Mainland fund review focused on NAV, cumulative NAV, holdings lag, benchmark fit, drawdown, fees, and liquidity. |
| Claude slash commands | Codex skill trigger plus workflow router. |
| Large agent bundles | One compact skill folder with progressive references. |

## Data Source Policy

Default allowed sources:

- Exchange, regulator, CNINFO, company IR, and fund company public disclosures.
- Public pages such as Eastmoney, Sina Finance, Tencent Finance, and similar non-paywalled quote/NAV pages.
- AKShare as a convenience wrapper around public endpoints.
- User-provided files.

Optional only:

- Tushare Pro or any token/points-based source, only when the user supplies access and explicitly asks for it.

Default disallowed:

- Wind, Choice, iFinD, Bloomberg, LSEG/Refinitiv Workspace, FactSet, S&P Capital IQ, Morningstar Direct, PitchBook, paid sell-side research, and paywall bypasses.

## Codex Usage

Use the skill folder directly from:

`china-stock-fund-analysis/`

For a persistent Codex install, copy or symlink that folder into the user's Codex skills directory. The skill is intentionally small enough for Codex to load quickly and then progressively read only the references needed for the task.

## Validation

The new skill should be validated with:

```bash
python C:\Users\26687\.codex\skills\.system\skill-creator\scripts\quick_validate.py china-stock-fund-analysis
python china-stock-fund-analysis\scripts\public_cn_market_data.py --help
python china-stock-fund-analysis\scripts\public_cn_market_data.py check
```

The `check` command may fail if AKShare is not installed; that is expected and should produce an explicit setup message rather than silently falling back to a paid data source.

## Remaining Extension Ideas

These are optional future improvements, not required for the current adaptation:

- Add deterministic report generators for common CSV/XLSX inputs.
- Add a separate installer script that copies the skill into the user's Codex skills directory.
- Add tests that run against recorded AKShare sample outputs, avoiding live network dependency.
- Add Chinese-language example prompts and expected outputs under a dedicated examples folder if the skill is later packaged for distribution.
