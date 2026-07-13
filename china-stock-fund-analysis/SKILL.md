---
name: china-stock-fund-analysis
description: Analyze China A-share stocks, ETFs, mainland mutual funds, public China macro/sector data, portfolios, watchlists, and quantitative investment research using public non-paywalled sources. Use for Chinese equity research, fund/ETF review, A-share data collection, stock screening, factor/backtest planning, portfolio risk diagnostics, watchlist change monitoring, research-paper-to-strategy interpretation, beginner-friendly investing explanations, and publication-ready research notes where Codex must cite accessible sources, record data provenance, avoid paid terminals by default, and distinguish facts, calculations, scenarios, and non-advice judgment.
---

# China Stock Fund Analysis

Use this skill for public-data China investing work: A-share/fund research, quant workflows, portfolio diagnostics, and beginner-facing explanations. Treat outputs as analyst work product for human review, not investment advice, trading instructions, or guaranteed-return claims.

This skill intentionally combines two modes:

- Research mode: rigorous data provenance, point-in-time thinking, quant diagnostics, and reproducible run logs.
- Beginner mode: plain-language explanation, risk framing, and concrete next checks without hiding uncertainty.

## Operating Rules

1. Verify current date and latest available data before using prices, NAVs, filings, index constituents, fund managers, rules, or market status.
2. Prefer primary public sources: exchange announcements, CNINFO filings, fund-company disclosures, regulator/exchange pages, index methodology pages, and official macro releases.
3. Use aggregators and wrappers as convenience layers only. Cross-check important figures against filings or official disclosures.
4. Record data cut-off, source URL, access date, source-specific code, normalized code, adjustment basis, currency, units, and whether data is TTM, annual, quarterly, daily, or point-in-time.
5. Separate `Fact`, `Calculation`, `Interpretation`, `Scenario`, and `Limitation`. Label assumptions and unresolved source conflicts.
6. Do not bypass paywalls, scrape logged-in portals, or present subscription-only estimates as public evidence.
7. Use Chinese output by default when the user writes in Chinese; preserve Chinese names with normalized tickers or fund codes.
8. Ask only when a missing choice materially changes the analysis, such as target universe, benchmark, rebalance rule, risk tolerance, or output format.
9. For quant work, check survivorship bias, look-ahead bias, suspensions, limit-up/limit-down, corporate actions, dividends, turnover, transaction costs, and benchmark alignment before interpreting results.
10. For beginners, explain what the result means, why it matters, what it cannot prove, the worst plausible misunderstanding, and what to check next.

## Workflow Router

Select one primary path and load only the needed references.

| User request | Primary workflow | Load |
| --- | --- | --- |
| Single A-share, HK/China-related company, earnings, or announcement | Stock / event research | `references/china-market-methodology.md`, then `references/report-templates.md` |
| Mainland mutual fund, ETF, LOF, QDII, FOF, index fund, money-market or bond fund | Fund / ETF analyst | `references/china-market-methodology.md`, then `references/report-templates.md` |
| Stock screen, peer set, factor shortlist, theme basket, or data endpoint planning | Data-first screening | `references/数据源注册表.md`, then `references/vertical-taxonomy.md` |
| Backtest, factor test, portfolio construction, IC/IR, robustness, or paper replication | Quant research | `references/量化研究方法论.md`, then `references/数据源注册表.md` |
| Research paper, PDF, announcement pack, thesis extraction, or reusable knowledge base | Knowledge workflow | `references/金融知识卡片模型.md`, then the relevant methodology reference |
| User portfolio, watchlist, overlap, concentration, drawdown, abnormal change, or rebalance scenario | Portfolio / watchlist risk analyst | `references/agent-playbooks.md`, then `references/china-market-methodology.md` |
| Beginner asks "what does this mean", "should I understand X", "how risky", or similar | Beginner explanation | `references/投资小白解释层.md`, plus the domain reference |
| Daily market regime, ETF rotation, capital flows, macro-policy scenario | Daily investment brief | `references/daily-multidimensional-framework.md`, then `references/report-templates.md` |
| Formal report, PDF, investment-report layout, publication-ready deliverable | Report publishing | `references/investment-report-standard.md`, then use `scripts/render_investment_report.py` |
| Skill handoff, 5.5 execution, release review, acceptance checklist, or validation gate | Skill release / handoff | `references/agent-playbooks.md`, then run `scripts/validate_skill.py` |
| User asks what sources are acceptable or a source fails | Source planning | `references/data-sources.md` and `references/数据源注册表.md` |

## Standard Execution Loop

1. Translate the request into scope: security/fund/universe, period, benchmark, data cut-off, user sophistication level, and output format.
2. Create a data plan from primary sources, public market pages, wrappers, and user files. Prefer a provider fallback path when a figure matters.
3. Collect or parse data. Keep a run log of queries, commands, local files, failures, and fallback decisions.
4. Audit data quality before analysis: date coverage, missing values, stale fields, units, adjustment basis, duplicate rows, source conflicts, and point-in-time availability.
5. Run the smallest defensible analysis first; add complexity only when it answers the user's question.
6. Report findings with sources, method, calculations, limitations, and next checks.
7. When the user is a beginner, add the beginner explanation layer from `references/投资小白解释层.md`.

## Execution Contracts

Use the reusable modules in `scripts/cn_finance/` when building or modifying workflow scripts:

- `contracts.py`: use `DataEnvelope`, `SourceRef`, `ProviderAttempt`, and `QualityFlag` to preserve request parameters, provider chain, source refs, data cut-off, quality flags, warnings, and raw hashes.
- `providers.py`: use `ProviderRouter` for public-data pulls. Start with `fixture` for user files or offline tests, then `akshare` for live convenience pulls when installed. Treat `fallback`, `error`, and `unverifiable` quality flags as analyst-visible limitations.
- `quant.py`: use calendar-aware return summaries, IC helpers, and statistics instead of ad hoc annualization.
- `strategy.py`: validate a strategy idea as a JSON `StrategySpec` before running or interpreting a backtest.

For publication-quality work, prefer outputs that include a data envelope or a run manifest. Do not rely on a bare CSV without source, cut-off, adjustment, and quality metadata.

## Quant Workflow

Use this workflow for transparent, low-cost, reproducible "ordinary-person quant finance" that can run on public prices, NAV series, filings, or user-provided CSV/XLSX files.

1. Define universe, eligibility filters, rebalance dates, signal, ranking rule, portfolio rule, transaction-cost assumption, benchmark, and data availability lag.
2. Run data audit before backtest: symbol normalization, date alignment, missing days, suspensions, ST/risk-warning status, limit-up/down handling, dividends, corporate actions, and stale fundamentals.
3. Start with diagnostics: factor coverage, distribution, winsorization/standardization rule, correlation, turnover, drawdown, liquidity, and worst periods.
4. For factor research, report quantile returns, IC/Rank IC, ICIR, hit rate, monotonicity, turnover, capacity proxy, and sector/size neutrality when relevant.
5. For portfolio tests, report total return, annualized return, volatility, max drawdown, Sharpe-like ratio, benchmark excess return, tracking error, turnover, cost sensitivity, and attribution.
6. Do robustness checks before drawing conclusions: walk-forward split, sub-periods, rebalance-frequency sensitivity, cost stress, parameter sensitivity, and out-of-sample caveats.
7. End with next checks and failure modes, not a trade instruction.

## Knowledge Workflow

Use this when the task involves papers, filings, PDF packs, strategy notes, or reusable research memory.

1. Split ingestion from interpretation: fetch/parse documents, then extract typed knowledge cards.
2. Preserve provenance on every card: `as_of`, source kind, URI/path, fetched/accessed date, content hash, extractor/model when used, confidence, citations, tags, and disclaimer.
3. Use flat cards for quick retrieval and tree notes for long documents such as papers or annual reports.
4. Do not treat extracted claims as market truth. Cross-check claims that affect valuation, backtests, or risk conclusions.

## Public Data Helpers

Use `scripts/public_cn_market_data.py` for quick public data pulls and local risk metrics. It uses AKShare only when installed and exits with an explicit setup message otherwise.

```bash
python china-stock-fund-analysis/scripts/public_cn_market_data.py check
python china-stock-fund-analysis/scripts/public_cn_market_data.py stock-history 600519 --start 20240101 --end 20241231 --adjust qfq --output kweichow_moutai.csv
python china-stock-fund-analysis/scripts/public_cn_market_data.py stock-history 600519 --start 20240101 --end 20241231 --adjust qfq --output kweichow_moutai.csv --envelope-output kweichow_moutai.envelope.json
python china-stock-fund-analysis/scripts/public_cn_market_data.py stock-history 600519 --provider-order fixture --fixture-path local_history.csv --envelope-output local_history.envelope.json
python china-stock-fund-analysis/scripts/public_cn_market_data.py stock-history 600519 --provider-order fixture,akshare --fixture-dir fixtures --envelope-output routed.envelope.json
python china-stock-fund-analysis/scripts/public_cn_market_data.py stock-info 600519
python china-stock-fund-analysis/scripts/public_cn_market_data.py stock-financial-indicator 600519 --start-year 2020
python china-stock-fund-analysis/scripts/public_cn_market_data.py fund-nav 000001 --output fund_000001_nav.csv
python china-stock-fund-analysis/scripts/public_cn_market_data.py trade-calendar --envelope-output trade_calendar.envelope.json
python china-stock-fund-analysis/scripts/public_cn_market_data.py stock-risk-warning --code 600519 --provider-order fixture,akshare --fixture-dir fixtures
python china-stock-fund-analysis/scripts/public_cn_market_data.py stock-announcements --code 600519 --keyword 年报 --date 20240714 --envelope-output announcements.envelope.json
python china-stock-fund-analysis/scripts/public_cn_market_data.py fund-holdings 000001 --year 2024 --envelope-output fund_holdings.envelope.json
python china-stock-fund-analysis/scripts/public_cn_market_data.py market-activity --envelope-output market_activity.envelope.json
python china-stock-fund-analysis/scripts/public_cn_market_data.py limit-up-pool --date 20240714 --envelope-output limit_pool.envelope.json
python china-stock-fund-analysis/scripts/public_cn_market_data.py risk-metrics fund_000001_nav.csv --date-col 净值日期 --value-col 单位净值
```

Use `scripts/render_investment_report.py` only after reading `references/investment-report-standard.md`. It requires `reportlab`.

Use `scripts/compose_research_note.py` to combine JSON outputs from data, quant, portfolio, or fund-overlap helpers into a readable Markdown research note before PDF/report polishing:

```bash
python china-stock-fund-analysis/scripts/compose_research_note.py --title "组合与回测汇总" --beginner --input portfolio=portfolio_summary.json --input backtest=topn_backtest.json --output research_note.md
```

Use `scripts/quant_research.py` for local CSV quant checks before heavier analysis:

```bash
python china-stock-fund-analysis/scripts/quant_research.py audit-csv prices.csv --date-col date --symbol-col symbol
python china-stock-fund-analysis/scripts/quant_research.py validate-strategy strategy.json
python china-stock-fund-analysis/scripts/quant_research.py topn-backtest factor_panel.csv --date-col date --symbol-col symbol --price-col close --signal-col quality_score --top-n 20 --cost 0.001
python china-stock-fund-analysis/scripts/quant_research.py topn-backtest factor_panel.csv --constraint-file a_share_constraints.csv --eligible-col eligible --st-col is_st --suspended-col suspended --limit-up-col limit_up --limit-down-col limit_down --exclude-st --exclude-suspended --no-buy-limit-up --no-sell-limit-down
python china-stock-fund-analysis/scripts/quant_research.py factor-diagnostics factor_panel.csv --date-col date --factor-col value_score --return-col forward_return --quantiles 5
```

Use `scripts/portfolio_analysis.py` for local portfolio concentration, exposure, and fund look-through overlap diagnostics:

```bash
python china-stock-fund-analysis/scripts/portfolio_analysis.py summary holdings.csv --code-col code --name-col name --weight-col weight --asset-type-col asset_type --sector-col sector
python china-stock-fund-analysis/scripts/portfolio_analysis.py summary holdings.csv --code-col code --value-col market_value --sector-col sector
python china-stock-fund-analysis/scripts/portfolio_analysis.py fund-overlap portfolio.csv fund_holdings.csv --portfolio-weight-col weight --portfolio-asset-type-col asset_type --holding-weight-col holding_weight --holding-name-col holding_name --holding-sector-col sector
```

Use `scripts/scenario_stress.py` to translate user-defined downside or macro/theme scenarios into approximate portfolio impact:

```bash
python china-stock-fund-analysis/scripts/scenario_stress.py portfolio holdings.csv scenario.csv --name-col name --weight-col weight --asset-type-col asset_type --sector-col sector --portfolio-value 100000
```

Use `scripts/fundamental_analysis.py` for local company fundamental and valuation attribution before writing a stock note:

```bash
python china-stock-fund-analysis/scripts/fundamental_analysis.py company financials.csv --valuation-file valuation.csv --gross-profit-col gross_profit --equity-col equity --assets-col assets --liabilities-col liabilities --operating-cashflow-col operating_cashflow
```

Use `scripts/watchlist_monitor.py` for investor-facing watchlist or portfolio change checks before writing a daily note:

```bash
python china-stock-fund-analysis/scripts/watchlist_monitor.py snapshot watchlist.csv --name-col name --asset-type-col asset_type --price-col price --weight-col weight --date-col date --output watchlist_snapshot.json
python china-stock-fund-analysis/scripts/watchlist_monitor.py diff previous_watchlist.csv current_watchlist.csv --name-col name --asset-type-col asset_type --price-col price --weight-col weight --date-col date --event-file announcements.csv --event-type-col type --output watchlist_diff.json
```

Use `scripts/knowledge_cards.py` to create provenance-preserving JSONL cards from local text or markdown before a paper-to-strategy or filing-review workflow:

```bash
python china-stock-fund-analysis/scripts/knowledge_cards.py paper_notes.md --output knowledge_cards.jsonl --type MethodCard --source-kind PDF
```

Use `scripts/validate_skill.py` after modifying bundled scripts or references. It runs dependency-free smoke checks for strategy contracts, fixture data routing, quant diagnostics, portfolio diagnostics, scenario stress, fundamental attribution, watchlist notes, knowledge-card provenance, and the handoff checklist:

```bash
python china-stock-fund-analysis/scripts/validate_skill.py
```

## Output Contract

Every substantive analysis should include:

- `Scope`: asset/universe, period, benchmark, currency, data cut-off, and user level.
- `Sources`: clickable public URLs or local file names, access dates, and source priority.
- `Method`: formulas, adjustment basis, peer set, benchmark, cost assumptions, and data lags.
- `Run log`: scripts/commands, source queries, local files, failures, and fallback choices.
- `Findings`: concise fact pattern and quantified drivers.
- `Risks`: data quality, liquidity, accounting, regulatory, concentration, style drift, benchmark mismatch, and model limitations.
- `Next checks`: concrete verification or robustness steps before relying on the output.

Avoid direct buy/sell instructions, personalized suitability claims without user-provided context, unsourced consensus estimates, and overprecise target prices when public evidence is sparse.
