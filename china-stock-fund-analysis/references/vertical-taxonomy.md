# Public China Finance Vertical Taxonomy

Use this taxonomy to choose reusable capabilities before starting analysis. It adapts an institutional financial-services plugin taxonomy to a public-data, China-market, individual-investor setting.

## 1. public-data-core

Purpose: source planning, data collection, citation, and reproducibility.

Capabilities:

- Official disclosures: CNINFO, exchange announcements, listed-company investor relations pages, fund-company disclosures.
- Public market pages: exchange quote pages, Eastmoney, Sina Finance, Tencent Finance, and other non-paywalled quote/NAV pages.
- Open-source wrappers: AKShare by default when installed; user-provided Tushare only when the user supplies a token and asks for it.
- User files: CSV, XLSX, PDF, fund factsheets, broker exports, manually downloaded pages.
- Data audit: code normalization, date cut-off, units, adjustment basis, missing values, duplicate rows, stale fields.

Default output: data-source plan, run log, and source-risk notes.

## 2. china-equity-research

Purpose: A-share/H-share/red-chip/CDR company analysis.

Capabilities:

- Company normalization: ticker, exchange, board, sector, ownership, listing history, ST/risk-warning status.
- Filing review: annual, interim, quarterly, audit opinion, profit warning, pledge, unlock, buyback, dividend, litigation, penalties, and related-party transactions.
- Financial analysis: revenue, margin, ROE, cash flow, capex, leverage, working capital, segment mix, and dividend capacity.
- Valuation: P/E, P/B, EV/EBITDA, EV/Sales, dividend yield, scenario tables, peer comparison, and sector-specific metrics.
- Governance and China-specific risks: controller, SOE policy role, related parties, pledge ratio, subsidies, procurement, and regulation.

Default output: stock deep dive, event review, or peer table.

## 3. china-fund-etf-research

Purpose: mainland mutual funds, ETFs, LOFs, QDII, FOFs, money market funds, and bond funds.

Capabilities:

- Product identity: code, class, manager, fund company, benchmark, inception, size, fees, custodian, liquidity.
- Performance: NAV/cumulative NAV, dividends, total return, volatility, max drawdown, benchmark excess return, rolling periods.
- Portfolio review: holdings lag, top ten holdings, sector/style allocation, concentration, turnover, bond duration/credit exposure.
- ETF/index checks: index methodology, tracking error, premium/discount, liquidity, creation/redemption notes.
- Fund suitability framing: objective/risk scenarios, fees, liquidity, and non-advice language.

Default output: fund review, ETF tracker, or fund-vs-benchmark table.

## 4. china-market-quant

Purpose: ordinary-person quant workflows from public data.

Capabilities:

- Screening: value, quality, growth, dividend, momentum, low-volatility, reversal, policy theme, and special-situation filters.
- Backtesting: universe definition, signal, rebalance rule, transaction cost, benchmark, holding period, and walk-forward sanity check.
- Risk metrics: total return, CAGR, volatility, max drawdown, Sharpe-like ratio, turnover, hit rate, worst periods, and correlation.
- Data pitfalls: survivorship bias, suspended stocks, ST status, limit-up/limit-down, corporate actions, dividends, fund NAV definitions.
- Journaling: trade log review, rule compliance, position sizing, and post-trade attribution.

Default output: reproducible screen/backtest note with data limitations.

## 5. portfolio-and-wealth

Purpose: holdings analysis and public-data risk diagnostics for individuals.

Capabilities:

- Holdings normalization: code, name, asset type, quantity/weight, cost basis if provided, account/currency, cash.
- Exposure decomposition: sector, theme, market-cap style, asset class, fund company, manager, single issuer, and liquidity.
- Overlap analysis: common top holdings across funds/ETFs when public holdings are available.
- Rebalance framing: allocation drift, concentration, drawdown tolerance, liquidity, fees, and scenario trade-offs.
- Personalization boundary: do not recommend trades or suitability without user-provided financial context.

Default output: portfolio dashboard, risk note, or rebalance scenario table.

## 6. macro-policy-sector

Purpose: China macro, policy, sector, and industry-chain context.

Capabilities:

- Macro releases: NBS, PBOC, SAFE, CSRC, exchanges, ministries, and official statistics when relevant.
- Sector mapping: upstream/downstream chain, demand drivers, capacity cycle, pricing, inventory, exports, subsidies, procurement.
- Policy tracking: regulations, consultations, implementation dates, affected listed companies, uncertainty.
- Thematic baskets: beneficiaries, losers, pure-play vs. diversified exposure, second-order effects.

Default output: sector primer, policy impact table, or thematic idea map.

## 7. ops-quality-compliance

Purpose: keep outputs verifiable and safe for human review.

Capabilities:

- Source audit: every important figure has a URL, document date, access date, and period.
- Calculation audit: formulas, units, annualization, adjustment basis, and benchmark alignment are visible.
- Quality checks: reconcile filings vs. aggregators, detect stale data, identify missing fields, and label uncertainty.
- Compliance language: research discussion only, no guaranteed returns, no personalized execution instructions.

Default output: quality checklist, source appendix, and limitations section.
