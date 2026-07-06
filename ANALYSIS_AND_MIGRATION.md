# Anthropic Financial Services Analysis and China Adaptation

## Scope

This project adapts ideas from `anthropics/financial-services` into a Codex-first skill for China public-market research. The supported deliverable is:

`china-stock-fund-analysis/`

The goal is not to recreate an institutional paid-data stack. The goal is to help ordinary users and analysts run better China stock, fund, portfolio, and simple quant workflows using public, non-paywalled, auditable data.

## Upstream Architecture

Anthropic's upstream repository is organized in two useful layers:

1. `Agent plugins`: named end-to-end workflow agents such as Market Researcher, Earnings Reviewer, Model Builder, Pitch Agent, GL Reconciler, and KYC Screener.
2. `Vertical plugins`: reusable skills, commands, and data connectors grouped by financial-services verticals such as financial analysis, equity research, private equity, wealth management, fund administration, and operations.

It also includes managed-agent cookbooks, partner plugins, MCP connectors, Microsoft 365 tooling, and validation scripts.

## What Transfers Well

- Workflow decomposition: research, data collection, modeling, QC, note writing, and human review.
- Progressive disclosure: keep the main skill concise and load task-specific references only when needed.
- Strong source attribution and explicit verification.
- Analyst-style templates: earnings notes, sector primers, peer comparisons, screens, and portfolio reports.
- Human-review framing: outputs are drafts, not authorized advice or execution.

## What Does Not Transfer Directly

- Paid connectors such as FactSet, LSEG, S&P Capital IQ, Morningstar Direct, Daloopa, Aiera, PitchBook, and similar tools.
- US filing defaults such as SEC EDGAR, 10-K, and 10-Q.
- US wealth-management assumptions such as IRA/Roth/401k and US tax-loss harvesting defaults.
- Long institutional report formats where a compact Codex workflow is enough.
- Enterprise agent orchestration that assumes Claude Cowork, slash commands, or managed subagents.

## China/Codex Adaptation

The adapted skill keeps the useful architecture but implements it as public-data markdown playbooks and helper scripts:

| Upstream idea | China/Codex replacement |
| --- | --- |
| Agent plugins | `references/agent-playbooks.md` with public-data workflow agents |
| Vertical plugins | `references/vertical-taxonomy.md` with reusable China public-market capability packs |
| Institutional data connectors | Official disclosures, public pages, AKShare when installed, and user-provided files |
| SEC/EDGAR workflow | CNINFO, exchange announcements, company IR, fund-company disclosures |
| Equity research workflows | A-share/H-share/company event reviews, peer screens, sector/theme primers |
| Wealth/fund workflows | Mainland mutual funds, ETFs, LOFs, QDII, FOFs, bond funds, money market funds |
| Modeling/QC discipline | Transparent formulas, run logs, source cut-offs, public-data caveats |
| Managed-agent publishing | Codex skill output standards and report templates |

## New Agent-Layer Design

The skill now defines these public-data agents:

- `Public Market Researcher`: sector/theme overview, industry chain, landscape, peer set, idea shortlist.
- `A-Share Earnings Reviewer`: annual/interim/quarterly report and announcement review.
- `China Stock Screener`: factor screens, peer comparison, candidate triage.
- `Fund and ETF Analyst`: NAV/performance, holdings, benchmark fit, manager/process review.
- `Portfolio Risk Analyst`: user holdings, concentration, drawdown, overlap, rebalance scenarios.
- `Retail Quant Builder`: simple reproducible screens/backtests from public data or user files.
- `Research Note Publisher`: final structure, citations, limitations, charts, review checklist.

## New Vertical Taxonomy

The skill now groups reusable methods into:

- `public-data-core`
- `china-equity-research`
- `china-fund-etf-research`
- `china-market-quant`
- `portfolio-and-wealth`
- `macro-policy-sector`
- `ops-quality-compliance`

This gives the skill enough classification depth without splitting it into many separate Codex skills too early.

## Public Data Policy

Default allowed sources:

- Exchange, regulator, CNINFO, company IR, and fund company public disclosures.
- NBS, PBOC, SAFE, customs, ministries, exchanges, and industry regulators.
- Public pages such as Eastmoney, Sina Finance, Tencent Finance, and similar non-paywalled pages.
- AKShare as a convenience wrapper around public endpoints.
- User-provided files.

Optional only:

- Tushare Pro or token/points-based sources, only when the user supplies access and explicitly asks for it.

Default disallowed:

- Wind, Choice, iFinD, Bloomberg, LSEG/Refinitiv Workspace, FactSet, S&P Capital IQ, Morningstar Direct, PitchBook, paid sell-side research, and paywall bypasses.

## Implementation Summary

Updated files:

- `china-stock-fund-analysis/SKILL.md`
- `china-stock-fund-analysis/agents/openai.yaml`
- `china-stock-fund-analysis/references/agent-playbooks.md`
- `china-stock-fund-analysis/references/vertical-taxonomy.md`
- `china-stock-fund-analysis/references/china-market-methodology.md`
- `china-stock-fund-analysis/references/data-sources.md`
- `china-stock-fund-analysis/references/report-templates.md`
- `china-stock-fund-analysis/scripts/public_cn_market_data.py`
- `README.md`

The helper script now supports:

- AKShare availability check.
- A-share historical prices.
- A-share spot row.
- A-share individual public info.
- A-share financial indicators.
- Mainland open-end fund NAV.
- Local CSV risk metrics for public-data or user-provided series.

## Validation

Run:

```bash
python -m py_compile china-stock-fund-analysis/scripts/public_cn_market_data.py
python china-stock-fund-analysis/scripts/public_cn_market_data.py --help
```

Optional if AKShare is installed:

```bash
python china-stock-fund-analysis/scripts/public_cn_market_data.py check
```

The `check` command may fail when AKShare is not installed. That is acceptable; it should fail with an explicit setup message rather than falling back to paid data.

## Future Extensions

- Add recorded sample datasets for deterministic script tests.
- Add example outputs for sector/theme research, event review, portfolio risk, and quant backtesting.
- Add a simple installer script that copies the skill into the user's Codex skills directory.
- Add optional report generators for user-provided CSV/XLSX holdings and NAV series.
