---
name: china-stock-fund-analysis
description: Analyze China A-share stocks, exchange-traded funds, mainland mutual funds, public China macro/sector data, personal portfolios, and simple quantitative strategies using public, non-paywalled sources. Use for Chinese equity research, stock screening, earnings and announcement review, fund NAV/performance analysis, ETF/index research, portfolio risk diagnostics, backtest planning, valuation sanity checks, and investor-facing research notes where Codex must cite accessible sources and avoid paid terminals or paywalled data.
---

# China Stock Fund Analysis

## Overview

Use this skill to produce source-backed analysis of China-listed stocks, funds, public datasets, and simple quantitative workflows without relying on Wind, Choice, Bloomberg, FactSet, LSEG, Morningstar Direct, S&P Capital IQ, or other paid terminals by default. Treat every output as analyst work product for human review, not investment advice or a trading instruction.

The internal structure borrows the useful pattern from Anthropic's financial-services repository: named workflow agents sit above reusable vertical capability packs. In this skill, those layers are implemented as markdown playbooks and references rather than paid-data plugins.

## Operating Rules

1. Verify the current date and latest available data before using market prices, NAVs, filings, rules, constituents, or fund managers.
2. Prefer public primary sources: exchange announcements, CNINFO filings, fund company disclosures, regulator/exchange pages, and accessible public data pages.
3. Use non-paywalled aggregators only as convenience layers. Cross-check important figures against filings or official disclosures.
4. State data cut-off, source URLs, adjustment basis, currency, units, and whether figures are TTM, annual, quarterly, or point-in-time.
5. Do not bypass paywalls, scrape logged-in portals, or present subscription-only estimates as if they were public.
6. Use Chinese output by default when the user writes in Chinese; preserve Chinese company/fund names alongside normalized tickers or fund codes.
7. Separate facts, calculations, and judgment. Make assumptions visible and label uncertain items.
8. For ambiguous requests, state the intended workflow and success criteria before doing heavy data work. Ask only when the missing choice changes the analysis materially.
9. Prefer reproducible calculations from downloaded CSV/XLSX/PDF/public pages. Keep a run log of source, query, adjustment basis, and formulas.

## Workflow Router

Select one primary path from the user request. Load only the references needed for that path.

| Request | Workflow | Load |
| --- | --- | --- |
| Single A-share or HK/China-related listed company | Stock deep dive | `references/china-market-methodology.md`, then `references/report-templates.md` |
| Earnings release, annual/interim/quarterly report, or major announcement | Event / earnings reviewer | `references/agent-playbooks.md`, then `references/china-market-methodology.md` |
| Sector, industry chain, policy theme, or thematic idea list | Market researcher | `references/agent-playbooks.md`, then `references/vertical-taxonomy.md` |
| Multiple stocks, factor screen, shortlist, or peer set | Stock screening / peer comparison | `references/vertical-taxonomy.md`, then `references/china-market-methodology.md` |
| Valuation, comps, DCF sanity check, dividend yield, or scenario table | Public valuation model | `references/china-market-methodology.md`, then `references/report-templates.md` |
| Mainland mutual fund, money market fund, bond fund, ETF, LOF, QDII, FOF, or index fund | Fund / ETF analyst | `references/china-market-methodology.md`, then `references/report-templates.md` |
| User portfolio, watchlist, risk, drawdown, position sizing, or rebalance check | Portfolio risk analyst | `references/agent-playbooks.md`, then `references/china-market-methodology.md` |
| Backtest, factor test, momentum/value/quality rule, or trade journal review | Quant workflow | `references/vertical-taxonomy.md`, then `references/china-market-methodology.md` |
| User asks what data sources are acceptable | Source planning | `references/data-sources.md` |
| Need a reusable report structure | Report drafting | `references/report-templates.md` |

## Agent-Layer Playbooks

Use `references/agent-playbooks.md` when the request is an end-to-end workflow rather than a single metric lookup. The default public-data agents are:

- `Public Market Researcher`: sector/theme overview, landscape, peer set, idea shortlist.
- `A-Share Earnings Reviewer`: filing/announcement event review, variance table, thesis impact.
- `China Stock Screener`: factor screen, peer comparison, candidate triage.
- `Fund and ETF Analyst`: product identity, NAV/performance, holdings, benchmark fit.
- `Portfolio Risk Analyst`: user-provided holdings, drawdown, concentration, rebalance watch items.
- `Retail Quant Builder`: simple reproducible screens/backtests from public data or user files.
- `Research Note Publisher`: final structure, citations, charts, limitations, and review checklist.

## Vertical Capability Packs

Use `references/vertical-taxonomy.md` when the user needs broader coverage or reusable methods. The public-data verticals are:

- `public-data-core`: official disclosures, exchange pages, AKShare, user files, citations.
- `china-equity-research`: stocks, boards, filings, earnings, governance, valuation.
- `china-fund-etf-research`: mutual funds, ETFs, LOFs, QDII, FOFs, money market and bond funds.
- `china-market-quant`: screening, factors, backtests, risk metrics, trade logs.
- `portfolio-and-wealth`: holdings analysis, allocation drift, concentration, liquidity, suitability framing.
- `macro-policy-sector`: macro releases, policy, industry chain, thematic mapping.
- `ops-quality-compliance`: data validation, source audit, no-advice language, reproducibility.

## Stock Workflow

1. Normalize the security: ticker, exchange, Chinese name, listing board, currency, sector, and whether it is A-share, B-share, H-share, red chip, ETF, or CDR.
2. Pull public market data: latest price, market cap, turnover, adjusted price history, valuation snapshots, and index/peer context.
3. Pull filings and announcements: annual report, latest quarterly report, interim report, audit opinion, guidance, major shareholder changes, pledges, litigation, regulatory penalties, and related-party transactions.
4. Build a compact financial view: revenue, gross margin, operating profit, net profit attributable to parent, EPS, ROE, operating cash flow, capex, cash/debt, working capital, and segment mix when disclosed.
5. Compare with peers using same-period and same-unit metrics. Avoid mixing Chinese GAAP and IFRS/US GAAP metrics without labeling.
6. Produce a conclusion framed as scenario/risk-reward analysis, not a trading recommendation unless the user explicitly asks for a rating-style note.

## Fund Workflow

1. Normalize the product: fund code, share class, fund type, benchmark, manager, inception date, size, fee schedule, custodian, and whether it is open-end, ETF, LOF, QDII, FOF, bond, money market, or index-enhanced.
2. Pull NAV and return series from public sources; identify whether the NAV is adjusted/cumulative and whether dividends are reinvested.
3. Read public fund disclosures: prospectus, periodic reports, portfolio holdings, top ten holdings, asset allocation, duration/credit exposure for bond funds, and tracking error for index funds.
4. Calculate performance and risk: annualized return, volatility, max drawdown, Sharpe-like ratio if risk-free assumptions are stated, rolling returns, benchmark excess return, ranking only when source/method is clear.
5. Analyze manager/process consistency: style drift, concentration, turnover, capacity pressure, fee burden, and benchmark fit.
6. Summarize suitability by objective and risk profile. Do not imply personalized advice without user-provided suitability facts.

## Quant Workflow

Use this workflow for "普通人的量化金融": transparent, low-cost, reproducible analysis that can run on public prices, NAV series, filings, or user-provided CSV/XLSX files.

1. Translate the idea into a testable rule: universe, rebalance frequency, signal, ranking rule, holding period, transaction cost assumption, and benchmark.
2. Confirm the data can be sourced publicly and consistently. Record survivorship, suspension, limit-up/limit-down, dividends, corporate actions, and fund NAV treatment.
3. Calculate simple diagnostics before any backtest: missing data, liquidity, turnover, outliers, drawdown, volatility, and correlation to major indexes.
4. Run the simplest defensible test first: historical ranking table, walk-forward split, or rules-based portfolio return. Do not optimize many parameters unless the user asks.
5. Report performance with caveats: total/annualized return, volatility, max drawdown, Sharpe-like ratio, hit rate, turnover, benchmark excess return, worst periods, and data limitations.
6. End with next checks, not a trade instruction: robustness tests, cost sensitivity, sample-period bias, and whether the public data is sufficient.

## Portfolio Workflow

1. Normalize holdings: code/name, asset type, quantity/weight, cost basis if provided, account currency, and user-provided constraints.
2. Classify exposures: stock/fund, sector, theme, market-cap style, factor tilt, top issuer, manager/fund-company concentration, and cash-like assets.
3. Measure risk from public prices or NAVs: trailing return, volatility, max drawdown, concentration, correlation, beta-like benchmark sensitivity, and liquidity.
4. Identify watch items: single-name concentration, crowded sector exposure, style drift, overlap across funds, redemption/liquidity mismatch, and tax/fee friction when disclosed.
5. Frame rebalance ideas as scenarios and questions for review, not personalized advice.

## Public Data Helper

Use `scripts/public_cn_market_data.py` when a quick public data pull is useful. It uses AKShare if installed and otherwise exits with an explicit setup message.

Examples:

```bash
python china-stock-fund-analysis/scripts/public_cn_market_data.py check
python china-stock-fund-analysis/scripts/public_cn_market_data.py stock-history 600519 --start 20240101 --end 20241231 --adjust qfq --output kweichow_moutai.csv
python china-stock-fund-analysis/scripts/public_cn_market_data.py stock-info 600519
python china-stock-fund-analysis/scripts/public_cn_market_data.py stock-financial-indicator 600519 --start-year 2020
python china-stock-fund-analysis/scripts/public_cn_market_data.py fund-nav 000001 --output fund_000001_nav.csv
python china-stock-fund-analysis/scripts/public_cn_market_data.py risk-metrics fund_000001_nav.csv --date-col 净值日期 --value-col 单位净值
```

The script is a convenience, not an authority. For publication-quality work, cite the underlying public pages or filings used to verify key figures.

## Output Standards

Every analysis should include:

- `Scope`: security/fund, market, period, currency, data cut-off.
- `Sources`: clickable public URLs and access dates.
- `Method`: adjustment basis, formulas, peer set, benchmark, assumptions.
- `Run log`: source queries, local files used, scripts/commands run, and any failed sources.
- `Findings`: concise fact pattern and quantified drivers.
- `Risks`: data limitations, liquidity, accounting, regulatory, concentration, style drift, or benchmark mismatch.
- `Next checks`: concrete items a human analyst should verify before relying on the output.

Avoid:

- Paid terminal references as defaults.
- Unsourced consensus estimates.
- Overprecise target prices when public data is sparse.
- Direct buy/sell instructions or personalized suitability claims.
