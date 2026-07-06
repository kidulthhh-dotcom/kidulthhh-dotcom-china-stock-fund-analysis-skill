# China Stock and Fund Methodology

Use this reference for metrics, calculations, and China-specific caveats.

## A-Share Stock Analysis

Core company checks:

- Business: main products, revenue by segment/geography, customer concentration, supply chain exposure.
- Financial quality: revenue growth, gross margin, operating margin, net margin, ROE, ROIC when calculable, operating cash flow/net profit, capex intensity, working-capital turns.
- Balance sheet: cash, interest-bearing debt, net cash/debt, short-term debt pressure, guarantees, contingent liabilities.
- Governance: controller, state ownership, related-party transactions, pledges, executive turnover, audit opinion, penalties.
- Market behavior: liquidity, turnover, index membership, ST/risk-warning status, unlock schedule, buybacks, dividends.

Valuation:

- Use P/E, P/B, EV/EBITDA, EV/Sales, dividend yield, and PEG only when meaningful for the sector.
- For banks/insurers/brokers, emphasize P/B, ROE, asset quality, capital adequacy, embedded value where disclosed.
- For cyclicals, normalize earnings across a cycle and avoid valuing peak margins as steady state.
- For loss-making growth companies, emphasize revenue quality, gross margin path, cash runway, and unit economics.
- For SOEs and high-dividend names, include payout policy, free cash flow, and policy/regulatory objectives.

Peer comparison rules:

- Keep peer sets narrow by industry, listing market, and accounting basis.
- State whether multiples are TTM, LYR, NTM, or manually estimated.
- If forward estimates are unavailable publicly, do not fabricate NTM metrics. Use trailing metrics or clearly labeled scenarios.

## Fund Analysis

Fund identity:

- Fund code, name, type, benchmark, inception, manager tenure, fund company, share classes, fees, size, liquidity constraints.
- For ETFs/index funds: index methodology, tracking error, premium/discount, liquidity, securities lending or derivatives if disclosed.
- For QDII: quota, overseas market exposure, FX impact, time-zone NAV delay.

Performance calculations:

- Use adjusted/cumulative NAV when calculating total return. If only unit NAV is available, disclose that dividends may be excluded.
- Annualized return: `(ending / beginning) ** (365 / days) - 1` for periods longer than one year.
- Volatility: annualize daily return standard deviation with `sqrt(252)` for exchange-traded products; state assumptions for open-end funds.
- Max drawdown: minimum percentage decline from prior peak in the NAV or price series.
- Excess return: fund return minus benchmark return over the same period.

Qualitative checks:

- Manager tenure and co-manager changes.
- Style stability using top holdings, sector exposure, market-cap exposure, turnover, and active share proxies.
- Concentration: top ten holdings weight, issuer concentration for bond funds, credit rating distribution if disclosed.
- Capacity: fund size changes, subscription restrictions, liquidity of underlying assets.
- Fees: management fee, custodian fee, sales/service fees, redemption fee schedule.

## China-Specific Caveats

- Public data can lag. Filings are authoritative for fundamentals; quote pages are convenient for market data.
- Fund holdings are periodic and delayed; do not imply current holdings unless disclosed.
- A-share daily price limits, trading halts, ST rules, and unlock events can dominate short-term risk.
- Policy, procurement, subsidies, and industry regulation can be core investment drivers.
- Retail fund rankings can be sensitive to category definitions and time windows.

## Compliance Language

Use neutral phrasing:

- Good: `This analysis is for research and discussion; it is not personalized investment advice.`
- Good: `The key question for further diligence is whether margin recovery is cyclical or structural.`
- Avoid: `Buy now`, `guaranteed upside`, `suitable for you`, or any instruction to execute trades.
