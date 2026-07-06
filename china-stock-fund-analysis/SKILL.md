---
name: china-stock-fund-analysis
description: Analyze China A-share stocks, exchange-traded funds, and mainland mutual funds using public, non-paywalled sources. Use for Chinese equity research, A-share screening, fund NAV/performance analysis, China sector comparison, public filings review, valuation sanity checks, and investor-facing research notes where Codex must cite accessible sources and avoid paid terminals or paywalled data.
---

# China Stock Fund Analysis

## Overview

Use this skill to produce source-backed analysis of China-listed stocks and funds without relying on Wind, Choice, Bloomberg, FactSet, LSEG, Morningstar Direct, S&P Capital IQ, or other paid terminals by default. Treat every output as analyst work product for human review, not investment advice or a trading instruction.

## Operating Rules

1. Verify the current date and latest available data before using market prices, NAVs, filings, rules, constituents, or fund managers.
2. Prefer public primary sources: exchange announcements, CNINFO filings, fund company disclosures, regulator/exchange pages, and accessible public data pages.
3. Use non-paywalled aggregators only as convenience layers. Cross-check important figures against filings or official disclosures.
4. State data cut-off, source URLs, adjustment basis, currency, units, and whether figures are TTM, annual, quarterly, or point-in-time.
5. Do not bypass paywalls, scrape logged-in portals, or present subscription-only estimates as if they were public.
6. Use Chinese output by default when the user writes in Chinese; preserve Chinese company/fund names alongside normalized tickers or fund codes.
7. Separate facts, calculations, and judgment. Make assumptions visible and label uncertain items.

## Workflow Router

Select one path from the user request:

| Request | Workflow | Load |
| --- | --- | --- |
| Single A-share or HK/China-related listed company | Stock deep dive | `references/china-market-methodology.md`, then `references/report-templates.md` |
| Multiple stocks, sector, or screen | Stock screening / peer comparison | `references/data-sources.md`, then `references/china-market-methodology.md` |
| Mainland mutual fund, money market fund, bond fund, ETF, LOF, or index fund | Fund analysis | `references/china-market-methodology.md`, then `references/report-templates.md` |
| User asks what data sources are acceptable | Source planning | `references/data-sources.md` |
| Need a reusable report structure | Report drafting | `references/report-templates.md` |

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

## Public Data Helper

Use `scripts/public_cn_market_data.py` when a quick public data pull is useful. It uses AKShare if installed and otherwise exits with an explicit setup message.

Examples:

```bash
python china-stock-fund-analysis/scripts/public_cn_market_data.py check
python china-stock-fund-analysis/scripts/public_cn_market_data.py stock-history 600519 --start 20240101 --end 20241231 --adjust qfq --output kweichow_moutai.csv
python china-stock-fund-analysis/scripts/public_cn_market_data.py fund-nav 000001 --output fund_000001_nav.csv
```

The script is a convenience, not an authority. For publication-quality work, cite the underlying public pages or filings used to verify key figures.

## Output Standards

Every analysis should include:

- `Scope`: security/fund, market, period, currency, data cut-off.
- `Sources`: clickable public URLs and access dates.
- `Method`: adjustment basis, formulas, peer set, benchmark, assumptions.
- `Findings`: concise fact pattern and quantified drivers.
- `Risks`: data limitations, liquidity, accounting, regulatory, concentration, style drift, or benchmark mismatch.
- `Next checks`: concrete items a human analyst should verify before relying on the output.

Avoid:

- Paid terminal references as defaults.
- Unsourced consensus estimates.
- Overprecise target prices when public data is sparse.
- Direct buy/sell instructions or personalized suitability claims.
