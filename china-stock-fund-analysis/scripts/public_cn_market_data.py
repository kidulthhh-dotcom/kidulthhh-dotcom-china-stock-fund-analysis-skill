#!/usr/bin/env python3
"""Public China market data helper.

This script intentionally uses AKShare only when it is already installed. It
does not require a paid token and does not hide data-source limitations.
"""

from __future__ import annotations

import argparse
import json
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


def command_check(_: argparse.Namespace) -> None:
    ak = load_akshare()
    version = getattr(ak, "__version__", "unknown")
    print(json.dumps({"akshare": "available", "version": version}, ensure_ascii=False))


def command_stock_history(args: argparse.Namespace) -> None:
    ak = load_akshare()
    symbol = normalize_six_digit_code(args.code)
    df = ak.stock_zh_a_hist(
        symbol=symbol,
        period=args.period,
        start_date=args.start,
        end_date=args.end,
        adjust=args.adjust,
    )
    write_frame(df, args.output, args.rows)


def command_stock_spot(args: argparse.Namespace) -> None:
    ak = load_akshare()
    symbol = normalize_six_digit_code(args.code)
    df = ak.stock_zh_a_spot_em()
    code_columns = [col for col in df.columns if str(col).lower() in {"代码", "code"}]
    if code_columns:
        df = df[df[code_columns[0]].astype(str).str.zfill(6) == symbol]
    else:
        print("Could not identify a code column; returning the raw first rows.", file=sys.stderr)
    write_frame(df, args.output, args.rows)


def command_fund_nav(args: argparse.Namespace) -> None:
    ak = load_akshare()
    symbol = normalize_six_digit_code(args.code)
    df = ak.fund_open_fund_info_em(symbol=symbol, indicator=args.indicator)
    write_frame(df, args.output, args.rows)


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

    fund_nav = subparsers.add_parser("fund-nav", help="Fetch open-end fund NAV trend.")
    fund_nav.add_argument("code", help="Six-digit mainland fund code, e.g. 000001.")
    fund_nav.add_argument("--indicator", default="单位净值走势", help="AKShare fund indicator.")
    fund_nav.add_argument("--output", help="Optional CSV output path.")
    fund_nav.add_argument("--rows", type=int, default=10)
    fund_nav.set_defaults(func=command_fund_nav)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
