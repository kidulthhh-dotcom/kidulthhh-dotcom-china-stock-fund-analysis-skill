# Public China Market Data Sources

Use this reference when planning data collection for China stocks or mainland funds. The default must be public and non-paywalled. If a source requires login, subscription, paid points, or institutional entitlement, treat it as optional user-provided data only.

## Source Priority

1. Primary public disclosures
   - Stock filings and announcements: exchange websites, CNINFO, company investor relations pages.
   - Fund disclosures: fund company websites, prospectuses, periodic reports, product announcements.
   - Regulatory context: CSRC, stock exchanges, Asset Management Association of China, PBOC, NBS, SAFE when relevant.
   - Macro and sector statistics: NBS, PBOC, SAFE, customs, ministries, exchanges, and industry regulators when relevant.
2. Public market data pages
   - Exchange quote pages, Eastmoney, Sina Finance, Tencent Finance, and similar public pages.
   - Use these for quotes, historical prices, fund NAV, volume, valuation snapshots, fund size, manager, and holdings summaries.
3. Open-source wrappers
   - AKShare is preferred for Codex automation because it exposes many public China market endpoints without a paid key.
   - Tushare Pro is not a default source because it needs a token and has point/permission constraints. Use only if the user supplies access and asks for it.
4. User-provided files
   - Broker exports, fund factsheets, manually downloaded CSV/XLSX, or PDFs are acceptable when the user provides them.

## Public-Data Connector Map

Use this map when planning a workflow. Prefer direct official pages for final citations and wrappers for reproducible pulls.

| Need | Public default | Automation path | Cross-check |
| --- | --- | --- | --- |
| A-share prices and turnover | Exchange quote pages, Eastmoney, Sina/Tencent public pages | AKShare stock endpoints when available | Compare latest quote date and adjustment basis |
| Filings and announcements | CNINFO, exchange websites, company IR | Manual download or web search to official filing | Reconcile title, date, period, and company code |
| Financial statements | Annual/interim/quarterly reports | AKShare/public aggregators for convenience | Official filing line items |
| Fund NAV and returns | Fund company pages, Eastmoney fund pages | AKShare fund endpoints when available | NAV date, unit NAV vs cumulative NAV, dividends |
| Fund holdings | Periodic reports, fund company disclosures | Public fund summary pages | Holdings report date and lag |
| Index/ETF data | Exchange/index company pages, fund prospectus, ETF pages | AKShare/index public endpoints when available | Index methodology and ETF premium/discount |
| Macro/industry | NBS, PBOC, SAFE, customs, ministries, exchange statistics | Official CSV/HTML downloads when public | Release date and revision notes |
| User portfolio | User-provided broker export or manual table | Local CSV/XLSX parsing | Code normalization and date alignment |

## Unacceptable Defaults

Do not use these as default requirements:

- Wind, Choice, iFinD, Bloomberg, Refinitiv/LSEG Workspace, FactSet, S&P Capital IQ, Morningstar Direct, PitchBook, paid sell-side research.
- Seeking paywall bypasses, login-only portals, or data from screenshots that cannot be cited.
- Consensus estimates without a public source. If unavailable, say consensus is not publicly verified.

## Ticker Normalization

Common conventions:

- Shanghai A-share: `600519.SH`, `601318.SH`; public pages may use `sh600519`.
- Shenzhen A-share: `000001.SZ`, `300750.SZ`; public pages may use `sz000001`.
- Beijing Stock Exchange: usually `.BJ`; verify the exact public source convention.
- Mainland mutual fund: six-digit fund code such as `000001`, `110022`.
- ETF/LOF on exchange: six-digit listed code; analyze as a fund product and as an exchange-traded security when both matter.

Always record the normalized code and the source-specific code used in any query.

## Cross-Checks

For stocks:

- Reconcile revenue, net profit, EPS, equity, cash flow, and dividends to the annual/interim/quarterly report.
- Reconcile total shares, restricted shares, and top shareholders to filings when ownership matters.
- Check whether price series is unadjusted, forward-adjusted, or backward-adjusted.
- Watch for trading halts, ST status, delisting risk warnings, backdoor listings, and large share pledges.

For funds:

- Reconcile NAV and cumulative NAV definitions.
- Check dividend handling before calculating total return.
- Compare holdings date to NAV/performance date; fund holdings lag.
- Distinguish fund company rankings from third-party rankings and disclose methodology.

For quant/backtests:

- Check survivorship bias in the universe definition.
- Confirm price adjustment basis before calculating returns.
- Identify suspended securities and missing trading days.
- Add transaction cost, slippage, and turnover assumptions.
- Avoid using data fields that were not available at the rebalance date.

For user-provided files:

- Preserve the original file name and sheet/table used.
- Do not infer missing cost basis, risk tolerance, tax status, or investment objective.
- Ask before using sensitive personal information that is not needed for the requested analysis.

## Citation Pattern

Use source notes like:

`Source: CNINFO 2025 annual report, accessed 2026-07-06; Eastmoney public fund NAV page, accessed 2026-07-06. Calculations by Codex.`

If web access or a source fails, state that directly and either use user-provided files or narrow the analysis.
