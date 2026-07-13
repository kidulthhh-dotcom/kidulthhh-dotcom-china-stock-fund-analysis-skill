#!/usr/bin/env python3
"""Small public-data quant helpers for local CSV research.

The helpers are intentionally conservative: they expose data quality and simple
strategy mechanics instead of hiding assumptions inside an opaque backtest.
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from datetime import date
from pathlib import Path
from typing import Any

from cn_finance.quant import correlation, mean, sample_std, summarize_returns
from cn_finance.strategy import StrategySpec


def parse_float(value: Any) -> float | None:
    if value is None:
        return None
    text = str(value).strip().replace(",", "")
    if not text or text in {"-", "--", "nan", "None", "null"}:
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


def parse_bool(value: Any) -> bool | None:
    if value is None:
        return None
    text = str(value).strip().lower()
    if not text or text in {"-", "--", "nan", "none", "null"}:
        return None
    true_values = {"1", "true", "t", "yes", "y", "是", "有", "st", "*st", "停牌", "涨停", "跌停"}
    false_values = {"0", "false", "f", "no", "n", "否", "无", "正常", "交易", "open"}
    if text in true_values:
        return True
    if text in false_values:
        return False
    return None


def read_csv(path: str) -> list[dict[str, str]]:
    with open(path, "r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def require_columns(rows: list[dict[str, str]], columns: list[str]) -> None:
    if not rows:
        raise SystemExit("CSV has no rows.")
    available = set(rows[0].keys())
    missing = [column for column in columns if column not in available]
    if missing:
        raise SystemExit(f"Missing column(s) {missing}. Available columns: {sorted(available)}")


def ranks(values: list[float]) -> list[float]:
    ordered = sorted(enumerate(values), key=lambda item: item[1])
    out = [0.0] * len(values)
    index = 0
    while index < len(ordered):
        end = index + 1
        while end < len(ordered) and ordered[end][1] == ordered[index][1]:
            end += 1
        rank = (index + end - 1) / 2.0 + 1.0
        for original_index, _ in ordered[index:end]:
            out[original_index] = rank
        index = end
    return out


def command_audit(args: argparse.Namespace) -> None:
    rows = read_csv(args.file)
    if not rows:
        raise SystemExit("CSV has no rows.")
    columns = list(rows[0].keys())
    missing_by_col = {
        column: sum(1 for row in rows if str(row.get(column, "")).strip() == "")
        for column in columns
    }
    summary = {
        "file": args.file,
        "rows": len(rows),
        "columns": columns,
        "missing_by_column": missing_by_col,
        "duplicate_rows": count_duplicates(rows),
    }
    if args.date_col and args.date_col in columns:
        dates = sorted({row.get(args.date_col, "") for row in rows if row.get(args.date_col, "")})
        summary["date_min"] = dates[0] if dates else None
        summary["date_max"] = dates[-1] if dates else None
        summary["unique_dates"] = len(dates)
    if args.symbol_col and args.symbol_col in columns:
        symbols = {row.get(args.symbol_col, "") for row in rows if row.get(args.symbol_col, "")}
        summary["unique_symbols"] = len(symbols)
    if args.date_col and args.symbol_col and args.date_col in columns and args.symbol_col in columns:
        keys = [(row.get(args.date_col, ""), row.get(args.symbol_col, "")) for row in rows]
        summary["duplicate_date_symbol_rows"] = len(keys) - len(set(keys))
    print(json.dumps(summary, ensure_ascii=False, indent=2))


def count_duplicates(rows: list[dict[str, str]]) -> int:
    seen: set[tuple[tuple[str, str], ...]] = set()
    duplicates = 0
    for row in rows:
        key = tuple(sorted((str(k), str(v)) for k, v in row.items()))
        if key in seen:
            duplicates += 1
        seen.add(key)
    return duplicates


def load_constraint_lookup(args: argparse.Namespace) -> dict[tuple[str, str], dict[str, str]]:
    if not getattr(args, "constraint_file", None):
        return {}
    rows = read_csv(args.constraint_file)
    require_columns(rows, [args.constraint_date_col, args.constraint_symbol_col])
    lookup: dict[tuple[str, str], dict[str, str]] = {}
    for row in rows:
        key = (str(row[args.constraint_date_col]), str(row[args.constraint_symbol_col]))
        lookup[key] = row
    return lookup


def merged_constraint_row(
    row: dict[str, str],
    constraint_lookup: dict[tuple[str, str], dict[str, str]],
    date_col: str,
    symbol_col: str,
) -> dict[str, str]:
    merged = dict(row)
    extra = constraint_lookup.get((str(row[date_col]), str(row[symbol_col])), {})
    merged.update(extra)
    return merged


def bool_from_column(row: dict[str, str], column: str | None) -> bool | None:
    if not column:
        return None
    return parse_bool(row.get(column))


def entry_exclusion_reason(row: dict[str, str], args: argparse.Namespace) -> str | None:
    eligible = bool_from_column(row, args.eligible_col)
    if eligible is False:
        return "not_eligible"
    if args.exclude_st and bool_from_column(row, args.st_col) is True:
        return "st_or_risk_warning"
    if args.exclude_suspended and bool_from_column(row, args.suspended_col) is True:
        return "suspended"
    if args.no_buy_limit_up and bool_from_column(row, args.limit_up_col) is True:
        return "limit_up_no_buy"
    return None


def exit_blocked_reason(row: dict[str, str] | None, args: argparse.Namespace) -> str | None:
    if row is None:
        return None
    if args.exclude_suspended and bool_from_column(row, args.suspended_col) is True:
        return "suspended_no_sell"
    if args.no_sell_limit_down and bool_from_column(row, args.limit_down_col) is True:
        return "limit_down_no_sell"
    return None


def build_next_returns(
    rows: list[dict[str, str]], date_col: str, symbol_col: str, price_col: str
) -> dict[tuple[str, str], float]:
    all_dates = sorted({str(row[date_col]) for row in rows if row.get(date_col)})
    by_symbol: dict[str, list[tuple[str, float]]] = defaultdict(list)
    for row in rows:
        price = parse_float(row.get(price_col))
        if price is None or price <= 0:
            continue
        by_symbol[str(row[symbol_col])].append((str(row[date_col]), price))

    next_returns: dict[tuple[str, str], float] = {}
    for symbol, points in by_symbol.items():
        price_by_date = {as_of: price for as_of, price in points}
        for index in range(len(all_dates) - 1):
            current_date = all_dates[index]
            next_date = all_dates[index + 1]
            price = price_by_date.get(current_date)
            next_price = price_by_date.get(next_date)
            if price is None or next_price is None:
                continue
            next_returns[(current_date, symbol)] = next_price / price - 1.0
    return next_returns


def command_topn_backtest(args: argparse.Namespace) -> None:
    rows = read_csv(args.file)
    require_columns(rows, [args.date_col, args.symbol_col, args.price_col, args.signal_col])
    constraint_lookup = load_constraint_lookup(args)
    next_returns = build_next_returns(rows, args.date_col, args.symbol_col, args.price_col)
    by_date: dict[str, list[dict[str, str]]] = defaultdict(list)
    row_by_key: dict[tuple[str, str], dict[str, str]] = {}
    for row in rows:
        as_of = str(row[args.date_col])
        symbol = str(row[args.symbol_col])
        merged = merged_constraint_row(row, constraint_lookup, args.date_col, args.symbol_col)
        by_date[as_of].append(merged)
        row_by_key[(as_of, symbol)] = merged

    portfolio_returns: list[float] = []
    benchmark_returns: list[float] = []
    turnover_values: list[float] = []
    previous_holdings: set[str] = set()
    selections: list[dict[str, Any]] = []
    return_dates: list[str] = []
    skipped_periods = 0
    excluded_counts: dict[str, int] = defaultdict(int)
    forced_hold_counts: dict[str, int] = defaultdict(int)

    for date in sorted(by_date):
        candidates = []
        universe_next_returns = []
        for row in by_date[date]:
            symbol = str(row[args.symbol_col])
            signal = parse_float(row.get(args.signal_col))
            next_ret = next_returns.get((date, symbol))
            if next_ret is not None:
                universe_next_returns.append(next_ret)
            reason = entry_exclusion_reason(row, args)
            if reason:
                excluded_counts[reason] += 1
                continue
            if signal is None or next_ret is None:
                continue
            candidates.append((signal, symbol, next_ret))

        ranked = sorted(candidates, key=lambda item: item[0], reverse=not args.ascending)
        desired = ranked[: args.top_n]
        desired_by_symbol = {symbol: (signal, next_ret) for signal, symbol, next_ret in desired}
        final_by_symbol = dict(desired_by_symbol)

        forced_holds: dict[str, str] = {}
        for symbol in previous_holdings - set(desired_by_symbol):
            current_row = row_by_key.get((date, symbol))
            reason = exit_blocked_reason(current_row, args)
            next_ret = next_returns.get((date, symbol))
            if reason and next_ret is not None:
                final_by_symbol[symbol] = (float("-inf"), next_ret)
                forced_holds[symbol] = reason
                forced_hold_counts[reason] += 1

        if len(final_by_symbol) < args.top_n:
            skipped_periods += 1
            continue

        holdings = set(final_by_symbol)
        if previous_holdings:
            buys = len(holdings - previous_holdings)
            sells = len(previous_holdings - holdings)
            turnover = (buys + sells) / max(len(holdings) + len(previous_holdings), 1)
        else:
            turnover = 1.0
        gross_ret = sum(next_ret for _, next_ret in final_by_symbol.values()) / len(final_by_symbol)
        net_ret = gross_ret - args.cost * turnover
        portfolio_returns.append(net_ret)
        if universe_next_returns:
            benchmark_returns.append(sum(universe_next_returns) / len(universe_next_returns))
        turnover_values.append(turnover)
        return_dates.append(date)
        previous_holdings = holdings
        selections.append(
            {
                "date": date,
                "holdings": sorted(holdings),
                "forced_holds": forced_holds,
                "gross_return": gross_ret,
                "net_return": net_ret,
            }
        )

    metrics = summarize_returns(portfolio_returns, args.periods_per_year, dates=return_dates).to_dict()
    benchmark = summarize_returns(benchmark_returns, args.periods_per_year, dates=return_dates[: len(benchmark_returns)]).to_dict()
    output = {
        "method": "simple next-period top-N equal-weight backtest",
        "file": args.file,
        "date_col": args.date_col,
        "symbol_col": args.symbol_col,
        "price_col": args.price_col,
        "signal_col": args.signal_col,
        "top_n": args.top_n,
        "ascending": args.ascending,
        "cost_per_turnover": args.cost,
        "metrics": metrics,
        "benchmark_equal_weight_universe": benchmark,
        "average_turnover": sum(turnover_values) / len(turnover_values) if turnover_values else None,
        "skipped_periods_with_insufficient_candidates": skipped_periods,
        "constraint_summary": {
            "constraint_file": args.constraint_file,
            "excluded_counts": dict(sorted(excluded_counts.items())),
            "forced_hold_counts": dict(sorted(forced_hold_counts.items())),
            "rules": {
                "eligible_col": args.eligible_col,
                "st_col": args.st_col,
                "suspended_col": args.suspended_col,
                "limit_up_col": args.limit_up_col,
                "limit_down_col": args.limit_down_col,
                "exclude_st": args.exclude_st,
                "exclude_suspended": args.exclude_suspended,
                "no_buy_limit_up": args.no_buy_limit_up,
                "no_sell_limit_down": args.no_sell_limit_down,
            },
        },
        "period_selections": selections[: args.preview_periods],
        "limitations": [
            "Uses same-date signal rows to select the next aligned market period; confirm signal disclosure lag before using fundamentals.",
            "Assumes equal weights and a simple turnover cost model.",
            "A-share execution constraints are approximate field-based filters, not an exchange-grade fill simulator.",
            "Does not model cash drag, lot size, tax/fee schedule changes, or corporate-action edge cases.",
        ],
    }
    print(json.dumps(output, ensure_ascii=False, indent=2))


def command_factor_diagnostics(args: argparse.Namespace) -> None:
    rows = read_csv(args.file)
    require_columns(rows, [args.date_col, args.factor_col, args.return_col])
    by_date: dict[str, list[tuple[float, float]]] = defaultdict(list)
    total_rows = 0
    usable_rows = 0
    for row in rows:
        total_rows += 1
        factor = parse_float(row.get(args.factor_col))
        fwd_return = parse_float(row.get(args.return_col))
        if factor is None or fwd_return is None:
            continue
        usable_rows += 1
        by_date[str(row[args.date_col])].append((factor, fwd_return))

    daily = []
    quantile_returns: dict[int, list[float]] = defaultdict(list)
    monotonic_periods = 0
    for as_of in sorted(by_date):
        points = by_date[as_of]
        if len(points) < args.min_names:
            continue
        factors = [item[0] for item in points]
        returns = [item[1] for item in points]
        ic = correlation(factors, returns)
        rank_ic = correlation(ranks(factors), ranks(returns))
        ordered = sorted(points, key=lambda item: item[0], reverse=not args.ascending)
        bucket_count = min(args.quantiles, len(ordered))
        for bucket in range(bucket_count):
            start = round(bucket * len(ordered) / bucket_count)
            end = round((bucket + 1) * len(ordered) / bucket_count)
            bucket_returns = [ret for _, ret in ordered[start:end]]
            if bucket_returns:
                quantile_returns[bucket + 1].append(sum(bucket_returns) / len(bucket_returns))
        bucket_means = [
            sum(quantile_returns[bucket][-1:] or [0.0]) for bucket in range(1, bucket_count + 1)
        ]
        if bucket_means == sorted(bucket_means, reverse=not args.ascending):
            monotonic_periods += 1
        daily.append({"date": as_of, "names": len(points), "ic": ic, "rank_ic": rank_ic})

    ic_values = [item["ic"] for item in daily if item["ic"] is not None]
    rank_ic_values = [item["rank_ic"] for item in daily if item["rank_ic"] is not None]
    output = {
        "method": "cross-sectional factor diagnostics",
        "file": args.file,
        "generated_at": date.today().isoformat(),
        "factor_col": args.factor_col,
        "forward_return_col": args.return_col,
        "total_rows": total_rows,
        "usable_rows": usable_rows,
        "coverage_ratio": usable_rows / total_rows if total_rows else None,
        "periods": len(daily),
        "mean_ic": mean(ic_values),
        "ic_std": sample_std(ic_values),
        "icir": None
        if not ic_values or not sample_std(ic_values)
        else mean(ic_values) / sample_std(ic_values),
        "mean_rank_ic": mean(rank_ic_values),
        "rank_ic_std": sample_std(rank_ic_values),
        "rank_icir": None
        if not rank_ic_values or not sample_std(rank_ic_values)
        else mean(rank_ic_values) / sample_std(rank_ic_values),
        "positive_ic_ratio": sum(1 for value in ic_values if value > 0) / len(ic_values) if ic_values else None,
        "positive_rank_ic_ratio": sum(1 for value in rank_ic_values if value > 0) / len(rank_ic_values) if rank_ic_values else None,
        "monotonic_period_ratio": monotonic_periods / len(daily) if daily else None,
        "quantile_mean_forward_returns": {
            str(bucket): sum(values) / len(values) for bucket, values in sorted(quantile_returns.items())
        },
        "period_details": daily[: args.preview_periods],
        "limitations": [
            "Assumes the forward-return column was built without look-ahead.",
            "Does not neutralize sector, size, liquidity, or beta exposures.",
            "Use disclosed_at dates for fundamentals before trusting these diagnostics.",
        ],
    }
    print(json.dumps(output, ensure_ascii=False, indent=2))


def command_validate_strategy(args: argparse.Namespace) -> None:
    try:
        spec = StrategySpec.from_json_file(args.file)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        raise SystemExit(f"Invalid strategy spec: {exc}") from exc
    print(json.dumps(spec.to_dict(), ensure_ascii=False, indent=2, sort_keys=True))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Local CSV quant research helpers.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    audit = subparsers.add_parser("audit-csv", help="Summarize CSV shape, missing values, dates, and symbols.")
    audit.add_argument("file")
    audit.add_argument("--date-col")
    audit.add_argument("--symbol-col")
    audit.set_defaults(func=command_audit)

    backtest = subparsers.add_parser("topn-backtest", help="Run a simple next-period top-N equal-weight backtest.")
    backtest.add_argument("file")
    backtest.add_argument("--date-col", default="date")
    backtest.add_argument("--symbol-col", default="symbol")
    backtest.add_argument("--price-col", default="price")
    backtest.add_argument("--signal-col", default="signal")
    backtest.add_argument("--top-n", type=int, default=5)
    backtest.add_argument("--ascending", action="store_true", help="Select the lowest signal values instead of highest.")
    backtest.add_argument("--cost", type=float, default=0.001, help="Cost charged per one-way turnover unit.")
    backtest.add_argument("--periods-per-year", type=int, default=252)
    backtest.add_argument("--preview-periods", type=int, default=5)
    backtest.add_argument("--constraint-file", help="Optional CSV with date/symbol constraint flags.")
    backtest.add_argument("--constraint-date-col", default="date")
    backtest.add_argument("--constraint-symbol-col", default="symbol")
    backtest.add_argument("--eligible-col", help="Boolean column; false rows cannot be bought.")
    backtest.add_argument("--st-col", help="Boolean ST/risk-warning column.")
    backtest.add_argument("--suspended-col", help="Boolean suspension column.")
    backtest.add_argument("--limit-up-col", help="Boolean limit-up column.")
    backtest.add_argument("--limit-down-col", help="Boolean limit-down column.")
    backtest.add_argument("--exclude-st", action="store_true", help="Exclude rows where --st-col is true.")
    backtest.add_argument("--exclude-suspended", action="store_true", help="Exclude suspended rows and keep prior suspended holdings.")
    backtest.add_argument("--no-buy-limit-up", action="store_true", help="Do not buy rows where --limit-up-col is true.")
    backtest.add_argument("--no-sell-limit-down", action="store_true", help="Keep prior holdings where --limit-down-col is true.")
    backtest.set_defaults(func=command_topn_backtest)

    factor = subparsers.add_parser("factor-diagnostics", help="Calculate IC, Rank IC, coverage, and quantile returns.")
    factor.add_argument("file")
    factor.add_argument("--date-col", default="date")
    factor.add_argument("--factor-col", default="factor")
    factor.add_argument("--return-col", default="forward_return")
    factor.add_argument("--quantiles", type=int, default=5)
    factor.add_argument("--min-names", type=int, default=5)
    factor.add_argument("--ascending", action="store_true", help="Lower factor values are better.")
    factor.add_argument("--preview-periods", type=int, default=5)
    factor.set_defaults(func=command_factor_diagnostics)

    strategy = subparsers.add_parser("validate-strategy", help="Validate a JSON strategy specification contract.")
    strategy.add_argument("file")
    strategy.set_defaults(func=command_validate_strategy)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
