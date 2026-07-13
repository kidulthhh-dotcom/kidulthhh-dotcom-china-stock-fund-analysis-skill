# China Stock and Fund Report Templates

Use these structures when the user asks for a research note, screening output, or fund review. Keep the output proportional to the request.

## A-Share Stock Deep Dive

1. Header
   - Company, ticker, exchange, sector, data cut-off, currency/unit.
2. One-page view
   - Business summary, latest market snapshot, key financials, valuation snapshot, three core debates.
3. Business and industry
   - Products, revenue drivers, market structure, policy/regulation, competitive position.
4. Financial analysis
   - 3-5 year history if available: revenue, profit, margins, cash flow, leverage, ROE, dividends.
5. Valuation and peers
   - Peer set rationale, trailing multiples, sector context, optional scenario table.
6. Catalysts and risks
   - Earnings, policy, capacity cycle, product launches, shareholder actions, unlocks, penalties.
7. Source and method appendix
   - Public URLs, access dates, formulas, data limitations.

## Stock Screen / Peer Comparison

Minimum output:

| Code | Name | Sector | Market cap | P/E TTM | P/B | ROE | Revenue growth | Net profit growth | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

Include:

- Screening criteria and why each threshold was chosen.
- Data date and source.
- Exclusions and missing data.
- Shortlist grouped by opportunity type: quality, value, turnaround, dividend, cyclical recovery, policy theme.

## Mainland Fund Review

1. Product identity
   - Fund code/name, category, benchmark, manager, inception, size, fees, share class.
2. Performance
   - NAV chart, total return, annualized return, drawdown, volatility, benchmark excess return.
3. Portfolio and style
   - Asset allocation, top holdings, sector/style exposure, concentration, turnover, style drift.
4. Manager and process
   - Manager tenure, fund company platform, mandate consistency, risk controls.
5. Fees/liquidity/tax notes
   - Fee schedule, redemption rules, premium/discount for exchange-traded products.
6. Suitability framing
   - What kind of objective/risk profile it may fit, and what to verify before use.
7. Sources and limitations
   - NAV/source URLs, report dates, holdings lag, benchmark methodology.

## Event / Earnings Review

Minimum output:

1. `Event`: company, code, filing/announcement type, disclosure date, reporting period.
2. `Headline read`: what changed and whether it supports, weakens, or leaves unchanged the key debate.
3. `Variance table`:

| Metric | Current | Prior/comparison | Change | Source |
| --- | --- | --- | --- | --- |

4. `Drivers`: revenue, margin, cost, impairment, cash flow, balance sheet, segment, and one-off items.
5. `Risks and follow-up`: questions for management/filing review and data limitations.
6. `Sources`: official filing URLs, access dates, and calculations by Codex.

## Sector / Theme Primer

1. Scope and angle.
2. Industry-chain map.
3. Policy and macro context.
4. Public listed universe and peer set rationale.
5. Key metrics table by company or fund.
6. Idea buckets: direct beneficiary, second-order beneficiary, defensive/dividend, turnaround, and avoid/watch.
7. Sources, missing data, and next checks.

## Quant Screen / Backtest Note

1. Question and hypothesis.
2. Universe, period, benchmark, rebalance rule, transaction cost, and exclusions.
3. Data audit: source, adjustment basis, missing values, survivorship limitations, suspensions/ST handling.
4. Results table:

| Strategy/screen | Total return | Annualized return | Volatility | Max drawdown | Sharpe-like | Turnover | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |

5. Robustness checks: subperiods, parameter sensitivity, cost sensitivity, and benchmark comparison.
6. Interpretation: what the result suggests, what it does not prove, and next checks.

## Portfolio Risk Dashboard

Minimum output:

- `Scope`: holdings date, assets covered, missing data, benchmark.
- `Allocation`: asset type, sector/theme, fund company/manager, single issuer, cash.
- `Risk`: trailing return, volatility, max drawdown, concentration, overlap, correlation when data supports it.
- `Watch items`: position concentration, style drift, fund overlap, liquidity, fees, policy/sector exposure.
- `Scenarios`: rebalance or risk-reduction options framed as trade-offs, not instructions.
- `Sources and assumptions`: user files, public prices/NAVs, formulas, and non-advice language.

## Script Output Research Note

Use `scripts/compose_research_note.py` when several helper scripts have produced JSON outputs and the user needs one readable Markdown note before a formal PDF.

Required sections:

- `60秒版`: the first few findings in plain language.
- `主要发现`: portfolio, scenario stress, fundamental attribution, watchlist, quant, data-envelope, and factor findings grouped as bullets.
- `风险与限制`: risk flags, scenario loss contributors, margin/cash-flow/valuation alerts, watchlist alerts, data quality flags, execution constraints, short-sample warnings, and source limitations.
- `小白解释`: include when `--beginner` is used, especially for concentration, fund overlap, scenario stress, fundamental attribution, watchlist alerts, and backtest caveats.
- `方法与复现`: list helper methods and input JSON paths.
- `下一步检查`: source/date/field verification, primary-source checks, and suitability context.

## Short Note Format

Use when the user asks for a quick read:

- `Bottom line`: 2-3 sentences.
- `What changed`: latest public facts.
- `Numbers that matter`: 5-8 metrics.
- `Watch items`: 3-5 items.
- `Sources`: public URLs and cut-off.

## Chart Ideas

Stocks:

- Revenue and net profit trend.
- Gross/operating/net margin trend.
- Operating cash flow vs. net profit.
- ROE and leverage decomposition.
- P/E or P/B history.
- Peer valuation scatter.

Funds:

- NAV/cumulative NAV indexed to 100.
- Rolling 1Y/3Y return if data supports it.
- Drawdown chart.
- Fund vs. benchmark cumulative return.
- Asset allocation and top holdings.
