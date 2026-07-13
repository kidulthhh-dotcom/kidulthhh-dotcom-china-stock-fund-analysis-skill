#!/usr/bin/env python3
"""Public China market data helper.

This script intentionally uses AKShare only when it is already installed. It
does not require a paid token and does not hide data-source limitations.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Any

from cn_finance.contracts import DataEnvelope, ProviderAttempt, QualityFlag, SourceRef
from cn_finance.providers import MarketDataRequest, build_router
from cn_finance.quant import summarize_returns


def load_akshare() -> Any:
    try:
        import akshare as ak  # type: ignore
    except ImportError as exc:
        raise SystemExit(
            "AKShare is not installed. Install it in the active Python "
            "environment with: pip install akshare\n"
            "This helper avoids paid-token sources by default."
        ) from exc
    return ak


def require_ak_function(ak: Any, name: str) -> Any:
    func = getattr(ak, name, None)
    if func is None:
        raise SystemExit(f"AKShare function {name} is not available in this version.")
    return func


def normalize_six_digit_code(code: str) -> str:
    digits = "".join(ch for ch in code if ch.isdigit())
    if len(digits) != 6:
        raise SystemExit(f"Expected a six-digit China security/fund code, got: {code}")
    return digits


def infer_data_cutoff(records: list[dict[str, Any]]) -> str | None:
    candidates = []
    for row in records:
        for key, value in row.items():
            lowered = str(key).lower()
            if "date" in lowered or "日期" in str(key) or "时间" in str(key):
                text = str(value).strip()
                if text:
                    candidates.append(text)
    return max(candidates) if candidates else None


def write_envelope(
    df: Any,
    envelope_output: str | None,
    request: dict[str, Any],
    provider: str = "AKShare",
) -> None:
    if not envelope_output:
        return
    records = df.to_dict(orient="records")
    attempt = ProviderAttempt.start(provider).finish("ok", rows=len(records))
    envelope = DataEnvelope(
        request=request,
        rows=records,
        provider_chain=[attempt],
        sources=[SourceRef(provider=provider, priority="convenience")],
        data_cutoff=infer_data_cutoff(records),
        quality_flags=[QualityFlag.OK],
        warnings=[
            "Aggregator output must be cross-checked against primary public disclosures before publication."
        ],
    )
    path = Path(envelope_output)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(envelope.to_json() + "\n", encoding="utf-8")
    print(f"Wrote data envelope to {path}", file=sys.stderr)


def write_frame(
    df: Any,
    output: str | None,
    rows: int,
    envelope_output: str | None = None,
    request: dict[str, Any] | None = None,
) -> None:
    write_envelope(df, envelope_output, request or {})
    if output:
        path = Path(output)
        path.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(path, index=False, encoding="utf-8-sig")
        print(f"Wrote {len(df)} rows to {path}")
        return

    preview = df.head(rows).to_dict(orient="records")
    print(json.dumps(preview, ensure_ascii=False, indent=2, default=str))
    if len(df) > rows:
        print(f"... {len(df) - rows} more rows not shown", file=sys.stderr)


def write_rows(records: list[dict[str, Any]], output: str | None, rows: int) -> None:
    if output:
        path = Path(output)
        path.parent.mkdir(parents=True, exist_ok=True)
        columns = list(records[0].keys()) if records else []
        for record in records:
            for key in record.keys():
                if key not in columns:
                    columns.append(key)
        with path.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=columns)
            writer.writeheader()
            writer.writerows(records)
        print(f"Wrote {len(records)} rows to {path}")
        return

    preview = records[:rows]
    print(json.dumps(preview, ensure_ascii=False, indent=2, default=str))
    if len(records) > rows:
        print(f"... {len(records) - rows} more rows not shown", file=sys.stderr)


def write_data_envelope(envelope: DataEnvelope, envelope_output: str | None) -> None:
    if not envelope_output:
        return
    path = Path(envelope_output)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(envelope.to_json() + "\n", encoding="utf-8")
    print(f"Wrote data envelope to {path}", file=sys.stderr)


def fetch_and_write(kind: str, args: argparse.Namespace) -> None:
    params = request_params(args)
    request = MarketDataRequest(kind=kind, params=params)
    router = build_router(args.provider_order, fixture_dir=args.fixture_dir)
    envelope = router.fetch(request)
    write_data_envelope(envelope, args.envelope_output)
    if not envelope.rows:
        raise SystemExit("; ".join(envelope.warnings))
    write_rows(envelope.rows, args.output, args.rows)


def parse_float(value: Any) -> float | None:
    if value is None:
        return None
    text = str(value).strip().replace(",", "")
    if not text or text in {"-", "--", "nan", "None"}:
        return None
    if text.endswith("%"):
        text = text[:-1]
        try:
            return float(text) / 100.0
        except ValueError:
            return None
    try:
        return float(text)
    except ValueError:
        return None


def read_value_series(path: str, date_col: str, value_col: str) -> list[tuple[str, float]]:
    with open(path, "r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        raise SystemExit(f"No rows found in {path}")
    missing = [col for col in (date_col, value_col) if col not in rows[0]]
    if missing:
        columns = ", ".join(rows[0].keys())
        raise SystemExit(f"Missing column(s) {missing}. Available columns: {columns}")

    series: list[tuple[str, float]] = []
    for row in rows:
        value = parse_float(row.get(value_col))
        if value is None or value <= 0:
            continue
        series.append((str(row.get(date_col, "")).strip(), value))
    if len(series) < 2:
        raise SystemExit("Need at least two positive observations to calculate returns.")
    return sorted(series, key=lambda item: item[0])


def calculate_risk_metrics(
    series: list[tuple[str, float]], periods_per_year: int, risk_free: float
) -> dict[str, Any]:
    values = [value for _, value in series]
    returns = [(values[i] / values[i - 1]) - 1.0 for i in range(1, len(values))]
    summary = summarize_returns(
        returns,
        periods_per_year=periods_per_year,
        dates=[item[0] for item in series],
        risk_free=risk_free,
    ).to_dict()

    return {
        "start_date": series[0][0],
        "end_date": series[-1][0],
        "observations": len(series),
        "total_return": summary["total_return"],
        "annualized_return": summary["annualized_return"],
        "annualized_volatility": summary["annualized_volatility"],
        "max_drawdown": summary["max_drawdown"],
        "sharpe_like": summary["sharpe_like"],
        "positive_period_ratio": summary["positive_period_ratio"],
        "annualization_method": summary["annualization_method"],
        "years": summary["years"],
        "warnings": summary["warnings"],
        "periods_per_year": periods_per_year,
        "risk_free_assumption": risk_free,
    }


def command_check(_: argparse.Namespace) -> None:
    ak = load_akshare()
    version = getattr(ak, "__version__", "unknown")
    print(json.dumps({"akshare": "available", "version": version}, ensure_ascii=False))


def command_stock_history(args: argparse.Namespace) -> None:
    fetch_and_write("stock_history", args)


def command_stock_spot(args: argparse.Namespace) -> None:
    fetch_and_write("stock_spot", args)


def command_stock_info(args: argparse.Namespace) -> None:
    fetch_and_write("stock_info", args)


def command_stock_financial_indicator(args: argparse.Namespace) -> None:
    fetch_and_write("stock_financial_indicator", args)


def command_fund_nav(args: argparse.Namespace) -> None:
    fetch_and_write("fund_nav", args)


def command_trade_calendar(args: argparse.Namespace) -> None:
    fetch_and_write("trade_calendar", args)


def command_stock_risk_warning(args: argparse.Namespace) -> None:
    fetch_and_write("stock_risk_warning", args)


def command_stock_announcements(args: argparse.Namespace) -> None:
    fetch_and_write("stock_announcements", args)


def command_fund_holdings(args: argparse.Namespace) -> None:
    fetch_and_write("fund_holdings", args)


def command_market_activity(args: argparse.Namespace) -> None:
    fetch_and_write("market_activity", args)


def command_limit_up_pool(args: argparse.Namespace) -> None:
    fetch_and_write("limit_up_pool", args)


def request_params(args: argparse.Namespace) -> dict[str, Any]:
    excluded = {"command", "func", "output", "rows", "envelope_output", "provider_order", "fixture_dir"}
    return {
        key: value
        for key, value in vars(args).items()
        if key not in excluded and value is not None and isinstance(value, (str, int, float, bool))
    }


def clean_request(args: argparse.Namespace) -> dict[str, Any]:
    return {
        key: value
        for key, value in vars(args).items()
        if key not in {"func"} and isinstance(value, (str, int, float, bool, type(None)))
    }


def add_envelope_argument(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--envelope-output",
        help="Optional JSON metadata envelope with request, rows, provider chain, source refs, quality flags, and raw hash.",
    )


def add_provider_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--provider-order",
        default="akshare",
        help="Comma-separated provider order. Supported: akshare, fixture.",
    )
    parser.add_argument(
        "--fixture-path",
        help="CSV or JSON fixture/user file for the fixture provider.",
    )
    parser.add_argument(
        "--fixture-dir",
        help="Directory containing fixture files named <kind>_<code>.csv.",
    )


def command_risk_metrics(args: argparse.Namespace) -> None:
    series = read_value_series(args.file, args.date_col, args.value_col)
    metrics = calculate_risk_metrics(series, args.periods_per_year, args.risk_free)
    text = json.dumps(metrics, ensure_ascii=False, indent=2)
    if args.output:
        path = Path(args.output)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text + "\n", encoding="utf-8")
        print(f"Wrote risk metrics to {path}")
        return
    print(text)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Fetch public China stock/fund data through AKShare when available."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    check = subparsers.add_parser("check", help="Check whether AKShare is installed.")
    check.set_defaults(func=command_check)

    stock_hist = subparsers.add_parser("stock-history", help="Fetch A-share historical prices.")
    stock_hist.add_argument("code", help="Six-digit A-share code, e.g. 600519.")
    stock_hist.add_argument("--start", default="20240101", help="Start date YYYYMMDD.")
    stock_hist.add_argument("--end", default="20241231", help="End date YYYYMMDD.")
    stock_hist.add_argument("--period", default="daily", choices=["daily", "weekly", "monthly"])
    stock_hist.add_argument("--adjust", default="", choices=["", "qfq", "hfq"], help="No adjust, qfq, or hfq.")
    stock_hist.add_argument("--output", help="Optional CSV output path.")
    add_envelope_argument(stock_hist)
    add_provider_arguments(stock_hist)
    stock_hist.add_argument("--rows", type=int, default=10, help="Preview rows when no output is set.")
    stock_hist.set_defaults(func=command_stock_history)

    stock_spot = subparsers.add_parser("stock-spot", help="Fetch current public A-share spot row.")
    stock_spot.add_argument("code", help="Six-digit A-share code, e.g. 600519.")
    stock_spot.add_argument("--output", help="Optional CSV output path.")
    add_envelope_argument(stock_spot)
    add_provider_arguments(stock_spot)
    stock_spot.add_argument("--rows", type=int, default=10)
    stock_spot.set_defaults(func=command_stock_spot)

    stock_info = subparsers.add_parser("stock-info", help="Fetch public A-share individual information.")
    stock_info.add_argument("code", help="Six-digit A-share code, e.g. 600519.")
    stock_info.add_argument("--output", help="Optional CSV output path.")
    add_envelope_argument(stock_info)
    add_provider_arguments(stock_info)
    stock_info.add_argument("--rows", type=int, default=20)
    stock_info.set_defaults(func=command_stock_info)

    stock_financial = subparsers.add_parser(
        "stock-financial-indicator", help="Fetch public A-share financial indicators."
    )
    stock_financial.add_argument("code", help="Six-digit A-share code, e.g. 600519.")
    stock_financial.add_argument("--start-year", default="2020", help="Start year, e.g. 2020.")
    stock_financial.add_argument("--output", help="Optional CSV output path.")
    add_envelope_argument(stock_financial)
    add_provider_arguments(stock_financial)
    stock_financial.add_argument("--rows", type=int, default=10)
    stock_financial.set_defaults(func=command_stock_financial_indicator)

    fund_nav = subparsers.add_parser("fund-nav", help="Fetch open-end fund NAV trend.")
    fund_nav.add_argument("code", help="Six-digit mainland fund code, e.g. 000001.")
    fund_nav.add_argument("--indicator", default="单位净值走势", help="AKShare fund indicator.")
    fund_nav.add_argument("--output", help="Optional CSV output path.")
    add_envelope_argument(fund_nav)
    add_provider_arguments(fund_nav)
    fund_nav.add_argument("--rows", type=int, default=10)
    fund_nav.set_defaults(func=command_fund_nav)

    trade_calendar = subparsers.add_parser("trade-calendar", help="Fetch public China trading calendar.")
    trade_calendar.add_argument("--output", help="Optional CSV output path.")
    add_envelope_argument(trade_calendar)
    add_provider_arguments(trade_calendar)
    trade_calendar.add_argument("--rows", type=int, default=20)
    trade_calendar.set_defaults(func=command_trade_calendar)

    risk_warning = subparsers.add_parser("stock-risk-warning", help="Fetch A-share ST/risk-warning board rows.")
    risk_warning.add_argument("--code", help="Optional six-digit A-share code to filter.")
    risk_warning.add_argument("--output", help="Optional CSV output path.")
    add_envelope_argument(risk_warning)
    add_provider_arguments(risk_warning)
    risk_warning.add_argument("--rows", type=int, default=20)
    risk_warning.set_defaults(func=command_stock_risk_warning)

    announcements = subparsers.add_parser("stock-announcements", help="Fetch or route public A-share announcements.")
    announcements.add_argument("--code", help="Optional six-digit A-share code to filter when the provider returns codes.")
    announcements.add_argument("--category", default="全部", help="Provider category/report type when supported.")
    announcements.add_argument("--date", help="Provider date parameter when supported, e.g. 20240714.")
    announcements.add_argument("--keyword", help="Optional keyword filter over returned rows.")
    announcements.add_argument("--page", default="1", help="Fallback page parameter for older provider signatures.")
    announcements.add_argument("--output", help="Optional CSV output path.")
    add_envelope_argument(announcements)
    add_provider_arguments(announcements)
    announcements.add_argument("--rows", type=int, default=20)
    announcements.set_defaults(func=command_stock_announcements)

    fund_holdings = subparsers.add_parser("fund-holdings", help="Fetch public fund portfolio holdings.")
    fund_holdings.add_argument("code", help="Six-digit mainland fund code, e.g. 000001.")
    fund_holdings.add_argument("--year", help="Report year when the provider supports it, e.g. 2024.")
    fund_holdings.add_argument("--output", help="Optional CSV output path.")
    add_envelope_argument(fund_holdings)
    add_provider_arguments(fund_holdings)
    fund_holdings.add_argument("--rows", type=int, default=20)
    fund_holdings.set_defaults(func=command_fund_holdings)

    market_activity = subparsers.add_parser("market-activity", help="Fetch public A-share market activity signals.")
    market_activity.add_argument("--output", help="Optional CSV output path.")
    add_envelope_argument(market_activity)
    add_provider_arguments(market_activity)
    market_activity.add_argument("--rows", type=int, default=20)
    market_activity.set_defaults(func=command_market_activity)

    limit_pool = subparsers.add_parser("limit-up-pool", help="Fetch public daily limit-up pool when available.")
    limit_pool.add_argument("--date", help="Date parameter when supported, e.g. 20240714.")
    limit_pool.add_argument("--output", help="Optional CSV output path.")
    add_envelope_argument(limit_pool)
    add_provider_arguments(limit_pool)
    limit_pool.add_argument("--rows", type=int, default=20)
    limit_pool.set_defaults(func=command_limit_up_pool)

    risk_metrics = subparsers.add_parser("risk-metrics", help="Calculate return/risk metrics from a local CSV.")
    risk_metrics.add_argument("file", help="CSV file with a date column and price/NAV/value column.")
    risk_metrics.add_argument("--date-col", required=True, help="Date column name.")
    risk_metrics.add_argument("--value-col", required=True, help="Price, NAV, or portfolio value column name.")
    risk_metrics.add_argument("--periods-per-year", type=int, default=252, help="Annualization periods, default 252.")
    risk_metrics.add_argument("--risk-free", type=float, default=0.0, help="Annual risk-free assumption as decimal.")
    risk_metrics.add_argument("--output", help="Optional JSON output path.")
    risk_metrics.set_defaults(func=command_risk_metrics)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
