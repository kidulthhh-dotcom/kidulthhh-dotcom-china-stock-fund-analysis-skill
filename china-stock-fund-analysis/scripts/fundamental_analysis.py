#!/usr/bin/env python3
"""Dependency-free fundamental and valuation attribution helpers.

The script turns local financial statement / valuation CSV files into a compact
investor-facing JSON summary. It is intentionally conservative: every output is
a review aid, not a price target or investment recommendation.
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any


EMPTY_VALUES = {"", "-", "--", "nan", "None", "none", "NULL", "null"}


def parse_float(value: Any) -> float | None:
    if value is None:
        return None
    text = str(value).strip().replace(",", "")
    if text in EMPTY_VALUES:
        return None
    if text.endswith("%"):
        try:
            return float(text[:-1]) / 100.0
        except ValueError:
            return None
    try:
        return float(text)
    except ValueError:
        return None


def read_csv(path: str | Path) -> list[dict[str, str]]:
    with open(path, "r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def require_columns(rows: list[dict[str, str]], columns: list[str]) -> None:
    if not rows:
        raise SystemExit("CSV has no rows.")
    available = set(rows[0].keys())
    missing = [column for column in columns if column and column not in available]
    if missing:
        raise SystemExit(f"Missing column(s) {missing}. Available columns: {sorted(available)}")


def safe_divide(numerator: float | None, denominator: float | None) -> float | None:
    if numerator is None or denominator in (None, 0):
        return None
    return numerator / denominator


def change(current: float | None, previous: float | None) -> float | None:
    if current is None or previous in (None, 0):
        return None
    return current / previous - 1.0


def spread(current: float | None, previous: float | None) -> float | None:
    if current is None or previous is None:
        return None
    return current - previous


def get(row: dict[str, str], column: str | None) -> float | None:
    if not column:
        return None
    return parse_float(row.get(column))


def build_period_metrics(rows: list[dict[str, str]], args: argparse.Namespace) -> list[dict[str, Any]]:
    require_columns(
        rows,
        [
            args.period_col,
            args.revenue_col,
            args.net_profit_col,
        ],
    )
    optional_columns = [
        args.gross_profit_col,
        args.cogs_col,
        args.equity_col,
        args.assets_col,
        args.liabilities_col,
        args.operating_cashflow_col,
    ]
    require_columns(rows, [column for column in optional_columns if column])

    metrics = []
    for row in sorted(rows, key=lambda item: str(item.get(args.period_col, ""))):
        revenue = get(row, args.revenue_col)
        net_profit = get(row, args.net_profit_col)
        gross_profit = get(row, args.gross_profit_col)
        cogs = get(row, args.cogs_col)
        if gross_profit is None and revenue is not None and cogs is not None:
            gross_profit = revenue - cogs
        equity = get(row, args.equity_col)
        assets = get(row, args.assets_col)
        liabilities = get(row, args.liabilities_col)
        operating_cashflow = get(row, args.operating_cashflow_col)
        metrics.append(
            {
                "period": str(row.get(args.period_col, "")).strip(),
                "revenue": revenue,
                "net_profit": net_profit,
                "gross_margin": safe_divide(gross_profit, revenue),
                "net_margin": safe_divide(net_profit, revenue),
                "roe": safe_divide(net_profit, equity),
                "roa": safe_divide(net_profit, assets),
                "asset_turnover": safe_divide(revenue, assets),
                "equity_multiplier": safe_divide(assets, equity),
                "debt_to_assets": safe_divide(liabilities, assets),
                "cash_conversion": safe_divide(operating_cashflow, net_profit),
                "operating_cashflow": operating_cashflow,
            }
        )
    for index, item in enumerate(metrics):
        previous = metrics[index - 1] if index > 0 else {}
        item["revenue_growth"] = change(item.get("revenue"), previous.get("revenue"))
        item["net_profit_growth"] = change(item.get("net_profit"), previous.get("net_profit"))
        item["gross_margin_change"] = spread(item.get("gross_margin"), previous.get("gross_margin"))
        item["net_margin_change"] = spread(item.get("net_margin"), previous.get("net_margin"))
        item["roe_change"] = spread(item.get("roe"), previous.get("roe"))
        item["debt_to_assets_change"] = spread(item.get("debt_to_assets"), previous.get("debt_to_assets"))
    return metrics


def load_valuation_rows(path: str | None, args: argparse.Namespace) -> list[dict[str, Any]]:
    if not path:
        return []
    rows = read_csv(path)
    require_columns(rows, [args.valuation_period_col])
    require_columns(rows, [column for column in [args.pe_col, args.pb_col, args.market_cap_col, args.dividend_yield_col] if column])
    out = []
    for row in sorted(rows, key=lambda item: str(item.get(args.valuation_period_col, ""))):
        out.append(
            {
                "period": str(row.get(args.valuation_period_col, "")).strip(),
                "pe_ttm": get(row, args.pe_col),
                "pb": get(row, args.pb_col),
                "market_cap": get(row, args.market_cap_col),
                "dividend_yield": get(row, args.dividend_yield_col),
            }
        )
    for index, item in enumerate(out):
        previous = out[index - 1] if index > 0 else {}
        item["pe_change"] = change(item.get("pe_ttm"), previous.get("pe_ttm"))
        item["pb_change"] = change(item.get("pb"), previous.get("pb"))
        item["market_cap_change"] = change(item.get("market_cap"), previous.get("market_cap"))
    return out


def latest_pair(items: list[dict[str, Any]]) -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
    if not items:
        return None, None
    latest = items[-1]
    previous = items[-2] if len(items) >= 2 else None
    return latest, previous


def driver_lines(latest: dict[str, Any], valuation: dict[str, Any] | None) -> list[str]:
    drivers = []
    if latest.get("revenue_growth") is not None:
        drivers.append(f"revenue_growth={latest['revenue_growth']:.2%}")
    if latest.get("net_profit_growth") is not None:
        drivers.append(f"net_profit_growth={latest['net_profit_growth']:.2%}")
    if latest.get("net_margin_change") is not None:
        drivers.append(f"net_margin_change={latest['net_margin_change']:.2%}")
    if latest.get("roe_change") is not None:
        drivers.append(f"roe_change={latest['roe_change']:.2%}")
    if valuation and valuation.get("pe_change") is not None:
        drivers.append(f"pe_change={valuation['pe_change']:.2%}")
    if valuation and valuation.get("market_cap_change") is not None:
        drivers.append(f"market_cap_change={valuation['market_cap_change']:.2%}")
    return drivers


def risk_flags(latest: dict[str, Any], valuation: dict[str, Any] | None) -> list[dict[str, Any]]:
    flags: list[dict[str, Any]] = []
    if latest.get("revenue_growth") is not None and latest["revenue_growth"] < -0.05:
        flags.append({"level": "medium", "issue": "revenue_decline", "value": latest["revenue_growth"]})
    if latest.get("net_profit_growth") is not None and latest["net_profit_growth"] < -0.10:
        flags.append({"level": "high", "issue": "profit_decline", "value": latest["net_profit_growth"]})
    if latest.get("net_margin_change") is not None and latest["net_margin_change"] < -0.02:
        flags.append({"level": "medium", "issue": "margin_pressure", "value": latest["net_margin_change"]})
    if latest.get("cash_conversion") is not None and latest.get("net_profit", 0) and latest["cash_conversion"] < 0.8:
        flags.append({"level": "medium", "issue": "weak_cash_conversion", "value": latest["cash_conversion"]})
    if latest.get("debt_to_assets") is not None and latest["debt_to_assets"] > 0.70:
        flags.append({"level": "medium", "issue": "high_leverage", "value": latest["debt_to_assets"]})
    if (
        valuation
        and valuation.get("pe_change") is not None
        and valuation["pe_change"] > 0.20
        and latest.get("net_profit_growth") is not None
        and latest["net_profit_growth"] <= 0
    ):
        flags.append(
            {
                "level": "medium",
                "issue": "valuation_expansion_without_profit_growth",
                "value": valuation["pe_change"],
            }
        )
    return flags


def beginner_takeaways(latest: dict[str, Any], valuation: dict[str, Any] | None) -> list[str]:
    lines = []
    if latest.get("net_profit_growth") is not None and latest["net_profit_growth"] > latest.get("revenue_growth", -999):
        lines.append("Profit grew faster than revenue; check whether margin improvement is sustainable or one-off.")
    if latest.get("net_margin_change") is not None and latest["net_margin_change"] < 0:
        lines.append("Net margin fell; the company may be earning less profit from each unit of revenue.")
    if latest.get("cash_conversion") is not None and latest["cash_conversion"] < 1:
        lines.append("Cash conversion is below profit; accounting profit has not fully turned into operating cash flow.")
    if valuation and valuation.get("pe_change") is not None and valuation["pe_change"] > 0:
        lines.append("PE expanded; part of the market-cap move may come from investors paying a higher multiple, not only earnings.")
    if not lines:
        lines.append("No single red flag dominates; still verify source periods, restatements, and industry context.")
    return lines


def command_company(args: argparse.Namespace) -> None:
    financial_rows = read_csv(args.financial_file)
    period_metrics = build_period_metrics(financial_rows, args)
    latest, previous = latest_pair(period_metrics)
    if latest is None:
        raise SystemExit("No usable financial rows.")
    valuation_rows = load_valuation_rows(args.valuation_file, args)
    latest_valuation, previous_valuation = latest_pair(valuation_rows)
    output = {
        "method": "fundamental valuation attribution",
        "financial_file": args.financial_file,
        "valuation_file": args.valuation_file,
        "periods": len(period_metrics),
        "latest_period": latest.get("period"),
        "previous_period": previous.get("period") if previous else None,
        "latest_metrics": latest,
        "previous_metrics": previous,
        "latest_valuation": latest_valuation,
        "previous_valuation": previous_valuation,
        "drivers": driver_lines(latest, latest_valuation),
        "risk_flags": risk_flags(latest, latest_valuation),
        "beginner_takeaways": beginner_takeaways(latest, latest_valuation),
        "limitations": [
            "Uses user-provided or wrapper-exported CSV fields; verify against original financial statements before publication.",
            "Growth and margin attribution is period-over-period and does not adjust for restatements, seasonality, or one-off gains.",
            "Valuation attribution is descriptive; it is not a price target, suitability assessment, or buy/sell signal.",
        ],
    }
    print(json.dumps(output, ensure_ascii=False, indent=2))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Analyze company fundamentals and valuation attribution from CSV files.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    company = subparsers.add_parser("company", help="Summarize fundamental trends and valuation attribution.")
    company.add_argument("financial_file")
    company.add_argument("--valuation-file")
    company.add_argument("--period-col", default="period")
    company.add_argument("--revenue-col", default="revenue")
    company.add_argument("--net-profit-col", default="net_profit")
    company.add_argument("--gross-profit-col")
    company.add_argument("--cogs-col")
    company.add_argument("--equity-col")
    company.add_argument("--assets-col")
    company.add_argument("--liabilities-col")
    company.add_argument("--operating-cashflow-col")
    company.add_argument("--valuation-period-col", default="period")
    company.add_argument("--pe-col", default="pe_ttm")
    company.add_argument("--pb-col", default="pb")
    company.add_argument("--market-cap-col", default="market_cap")
    company.add_argument("--dividend-yield-col")
    company.set_defaults(func=command_company)
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
