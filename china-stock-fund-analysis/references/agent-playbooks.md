# Public China Finance Agent Playbooks

Use these playbooks when the user asks for an end-to-end workflow. They mirror the "agent layer" pattern from broader financial-services workflows, but every default data source must remain public, non-paywalled, and reproducible.

## Public Market Researcher

Use for sector, industry chain, policy theme, or thematic idea requests.

Deliver:

1. Scope: theme, sector boundary, universe, time horizon, and whether the output is a primer, shortlist, or deep note.
2. Industry map: value chain, listed players, public/private split, policy/regulation, demand drivers, capacity cycle, and recent changes.
3. Public data pack: macro/industry series, exchange classifications, filings, official statistics, and accessible market data pages.
4. Peer set: 8-15 listed names where possible, with rationale and exclusions.
5. Idea shortlist: 3-8 candidates grouped by quality, value, dividend, turnaround, policy beneficiary, or cyclical recovery.
6. Review gates: missing data, stale public figures, and claims that require paid research or user-provided files.

## A-Share Earnings Reviewer

Use for annual reports, interim reports, quarterly reports, earnings releases, guidance, profit warnings, and major announcements.

Deliver:

1. Event facts: document date, reporting period, source URL, filing type, and what changed.
2. Variance table: current period vs. prior period and, only if publicly sourced, vs. guidance or consensus.
3. Drivers: revenue, margin, expense, impairment, investment income, tax, working capital, cash flow, and segment mix.
4. Management language: guidance, risk factors, capex, capacity, orders/backlog, pricing, and policy exposure.
5. Thesis impact: what supports, weakens, or leaves unchanged the prior investment debate.
6. Follow-up questions: the 5-10 items a human analyst should verify before relying on the note.

Avoid claiming a beat/miss vs. consensus unless the estimate source is public and dated.

## China Stock Screener

Use for "screen for", "find ideas", "what looks interesting", peer comparisons, or watchlist construction.

Workflow:

1. Define universe: exchange/board, market cap, liquidity, sector, ST status, listing age, and exclusion rules.
2. Choose one primary style: value, quality, growth, dividend, momentum, reversal, low volatility, policy theme, or special situation.
3. Select public fields: price history, trailing financials, dividends, filings, ownership, pledge/unlock events, and public valuation snapshots.
4. Rank and bucket results. Do not overfit a single composite score unless the user asked for a model.
5. Present a shortlist and a reject list with the most important missing or disqualifying data.

## Fund and ETF Analyst

Use for mutual funds, ETFs, LOFs, QDII, FOFs, money market funds, bond funds, and index-enhanced products.

Deliver:

1. Product identity: code, share class, type, benchmark, manager, fund company, inception, size, fees, custodian, and liquidity.
2. Performance: NAV/cumulative NAV treatment, total return, annualized return, volatility, max drawdown, benchmark excess return, and rolling periods.
3. Portfolio: holdings date, asset allocation, top holdings, sector/style exposure, concentration, credit/duration exposure for bond funds, and index tracking details.
4. Process: manager tenure, style consistency, turnover, capacity, subscription restrictions, and fee drag.
5. Suitability framing: objective/risk profile scenarios plus explicit non-advice language.

## Portfolio Risk Analyst

Use for user-provided holdings, watchlists, rebalance questions, risk dashboards, and "am I too concentrated" checks.

Deliver:

1. Holdings normalization and assumptions.
2. Exposure table by asset type, sector/theme, single issuer, fund manager, fund company, currency, and liquidity.
3. Risk diagnostics using public prices/NAVs when available: trailing return, volatility, max drawdown, correlation, benchmark sensitivity, and worst periods.
4. Overlap check for funds and ETFs based on latest public holdings.
5. Rebalance scenarios framed as trade-offs rather than instructions.

## Retail Quant Builder

Use for simple, reproducible quantitative finance.

Workflow:

1. Convert the idea into rules that can be tested from public data.
2. Start with a baseline benchmark and a no-trade or equal-weight comparison.
3. Use conservative assumptions for fees, slippage, suspensions, daily price limits, and missing data.
4. Prefer robust tables and charts over complex models: signal distribution, decile returns, drawdown, turnover, and cost sensitivity.
5. Flag overfitting whenever the user changes many parameters after seeing results.

Good beginner strategies to test:

- Index/fund fixed-investment schedule vs. lump sum.
- ETF momentum or moving-average risk switch.
- Dividend/value/quality stock screen with quarterly rebalance.
- Fund manager/style persistence check.
- Portfolio concentration and drawdown stress replay.

## Research Note Publisher

Use at the end of any workflow when the user asks for a polished note.

Checklist:

- Source URLs and access dates are present.
- Every number has a source or is marked as calculated by Codex.
- Data cut-off, currency, unit, adjustment basis, and period are visible.
- Facts, calculations, and judgment are separated.
- Limitations and next checks are concrete.
- The note does not give personalized investment advice or execution instructions.
