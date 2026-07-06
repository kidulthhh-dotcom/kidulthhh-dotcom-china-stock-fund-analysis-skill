#!/usr/bin/env python3
"""Public China market data helper.

This script intentionally uses AKShare only when it is already installed. It
does not require a paid token and does not hide data-source limitations.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from pathlib import Path
from typing import Any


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


def write_frame(df: Any, output: str | None, rows: int) -> None:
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
    total_return = (values[-1] / values[0]) - 1.0
    years = max(len(returns) / periods_per_year, 1 / periods_per_year)
    annualized_return = (1.0 + total_return) ** (1.0 / years) - 1.0
    mean_return = sum(returns) / len(returns)
    variance = sum((ret - mean_return) ** 2 for ret in returns) / max(len(returns) - 1, 1)
    volatility = math.sqrt(variance) * math.sqrt(periods_per_year)

    peak = values[0]
    max_drawdown = 0.0
    for value in values:
        peak = max(peak, value)
        drawdown = (value / peak) - 1.0
        max_drawdown = min(max_drawdown, drawdown)

    sharpe_like = None if volatility == 0 else (annualized_return - risk_free) / volatility
    positive_periods = sum(1 for ret in returns if ret > 0)

    return {
        "start_date": series[0][0],
        "end_date": series[-1][0],
        "observations": len(series),
        "total_return": total_return,
        "annualized_return": annualized_return,
        "annualized_volatility": volatility,
        "max_drawdown": max_drawdown,
        "sharpe_like": sharpe_like,
        "positive_period_ratio": positive_periods / len(returns),
        "periods_per_year": periods_per_year,
        "risk_free_assumption": risk_free,
    }


def command_check(_: argparse.Namespace) -> None:
    ak = load_akshare()
    version = getattr(ak, "__version__", "unknown")
    print(json.dumps({"akshare": "available", "version": version}, ensure_ascii=False))


def command_stock_history(args: argparse.Namespace) -> None:
    ak = load_akshare()
    func = require_ak_function(ak, "stock_zh_a_hist")
    symbol = normalize_six_digit_code(args.code)
    df = func(
        symbol=symbol,
        period=args.period,
        start_date=args.start,
        end_date=args.end,
        adjust=args.adjust,
    )
    write_frame(df, args.output, args.rows)


def command_stock_spot(args: argparse.Namespace) -> None:
    ak = load_akshare()
    func = require_ak_function(ak, "stock_zh_a_spot_em")
    symbol = normalize_six_digit_code(args.code)
    df = func()
    code_columns = [col for col in df.columns if str(col).lower() in {"代码", "证券代码", "code"}]
    if code_columns:
        df = df[df[code_columns[0]].astype(str).str.zfill(6) == symbol]
    else:
        print("Could not identify a code column; returning the raw first rows.", file=sys.stderr)
    write_frame(df, args.output, args.rows)


def command_stock_info(args: argparse.Namespace) -> None:
    ak = load_akshare()
    func = require_ak_function(ak, "stock_individual_info_em")
    symbol = normalize_six_digit_code(args.code)
    df = func(symbol=symbol)
    write_frame(df, args.output, args.rows)


def command_stock_financial_indicator(args: argparse.Namespace) -> None:
    ak = load_akshare()
    func = require_ak_function(ak, "stock_financial_analysis_indicator")
    symbol = normalize_six_digit_code(args.code)
    df = func(symbol=symbol, start_year=args.start_year)
    write_frame(df, args.output, args.rows)


def command_fund_nav(args: argparse.Namespace) -> None:
    ak = load_akshare()
    func = require_ak_function(ak, "fund_open_fund_info_em")
    symbol = normalize_six_digit_code(args.code)
    df = func(symbol=symbol, indicator=args.indicator)
    write_frame(df, args.output, args.rows)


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
    stock_hist.add_argument("--rows", type=int, default=10, help="Preview rows when no output is set.")
    stock_hist.set_defaults(func=command_stock_history)

    stock_spot = subparsers.add_parser("stock-spot", help="Fetch current public A-share spot row.")
    stock_spot.add_argument("code", help="Six-digit A-share code, e.g. 600519.")
    stock_spot.add_argument("--output", help="Optional CSV output path.")
    stock_spot.add_argument("--rows", type=int, default=10)
    stock_spot.set_defaults(func=command_stock_spot)

    stock_info = subparsers.add_parser("stock-info", help="Fetch public A-share individual information.")
    stock_info.add_argument("code", help="Six-digit A-share code, e.g. 600519.")
    stock_info.add_argument("--output", help="Optional CSV output path.")
    stock_info.add_argument("--rows", type=int, default=20)
    stock_info.set_defaults(func=command_stock_info)

    stock_financial = subparsers.add_parser(
        "stock-financial-indicator", help="Fetch public A-share financial indicators."
    )
    stock_financial.add_argument("code", help="Six-digit A-share code, e.g. 600519.")
    stock_financial.add_argument("--start-year", default="2020", help="Start year, e.g. 2020.")
    stock_financial.add_argument("--output", help="Optional CSV output path.")
    stock_financial.add_argument("--rows", type=int, default=10)
    stock_financial.set_defaults(func=command_stock_financial_indicator)

    fund_nav = subparsers.add_parser("fund-nav", help="Fetch open-end fund NAV trend.")
    fund_nav.add_argument("code", help="Six-digit mainland fund code, e.g. 000001.")
    fund_nav.add_argument("--indicator", default="单位净值走势", help="AKShare fund indicator.")
    fund_nav.add_argument("--output", help="Optional CSV output path.")
    fund_nav.add_argument("--rows", type=int, default=10)
    fund_nav.set_defaults(func=command_fund_nav)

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
