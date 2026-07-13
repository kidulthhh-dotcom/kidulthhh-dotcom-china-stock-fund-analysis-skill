#!/usr/bin/env python3
"""Local portfolio and fund-overlap helpers.

These helpers work with user-provided CSV files and public fund holding exports.
They are deliberately dependency-free so portfolio diagnostics remain available
even when market-data packages are not installed.
"""

from __future__ import annotations

import argparse
import csv
import itertools
import json
from collections import defaultdict
from pathlib import Path
from typing import Any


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


def read_csv(path: str) -> list[dict[str, str]]:
    with open(path, "r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def require_columns(rows: list[dict[str, str]], columns: list[str]) -> None:
    if not rows:
        raise SystemExit("CSV has no rows.")
    available = set(rows[0].keys())
    missing = [column for column in columns if column and column not in available]
    if missing:
        raise SystemExit(f"Missing column(s) {missing}. Available columns: {sorted(available)}")


def normalize_weight(value: float) -> float:
    return value / 100.0 if value > 1.5 else value


def normalized_portfolio_rows(
    rows: list[dict[str, str]],
    code_col: str,
    name_col: str | None,
    weight_col: str | None,
    value_col: str | None,
    asset_type_col: str | None,
    sector_col: str | None,
) -> list[dict[str, Any]]:
    require_columns(rows, [code_col])
    if weight_col:
        require_columns(rows, [weight_col])
    if value_col:
        require_columns(rows, [value_col])

    raw_weights: list[float] = []
    if weight_col:
        for row in rows:
            raw_weights.append(normalize_weight(parse_float(row.get(weight_col)) or 0.0))
    elif value_col:
        values = [parse_float(row.get(value_col)) or 0.0 for row in rows]
        total_value = sum(value for value in values if value > 0)
        raw_weights = [value / total_value if total_value else 0.0 for value in values]
    else:
        raw_weights = [1.0 / len(rows)] * len(rows)

    total_weight = sum(raw_weights)
    weights = [weight / total_weight for weight in raw_weights] if total_weight else raw_weights
    normalized = []
    for row, weight in zip(rows, weights):
        code = str(row.get(code_col, "")).strip()
        normalized.append(
            {
                "code": code,
                "name": str(row.get(name_col, code)).strip() if name_col else code,
                "weight": weight,
                "asset_type": str(row.get(asset_type_col, "unknown")).strip() if asset_type_col else "unknown",
                "sector": str(row.get(sector_col, "unknown")).strip() if sector_col else "unknown",
                "raw": row,
            }
        )
    return normalized


def aggregate_weight(rows: list[dict[str, Any]], key: str) -> list[dict[str, Any]]:
    totals: dict[str, float] = defaultdict(float)
    for row in rows:
        totals[str(row.get(key, "unknown"))] += float(row["weight"])
    return [
        {key: name, "weight": weight}
        for name, weight in sorted(totals.items(), key=lambda item: item[1], reverse=True)
    ]


def concentration_flags(
    top_holdings: list[dict[str, Any]], sector_exposure: list[dict[str, Any]], hhi: float
) -> list[dict[str, Any]]:
    flags = []
    top1 = top_holdings[0]["weight"] if top_holdings else 0.0
    top5 = sum(item["weight"] for item in top_holdings[:5])
    max_sector = sector_exposure[0]["weight"] if sector_exposure else 0.0
    if top1 >= 0.20:
        flags.append({"level": "high", "issue": "single_position_concentration", "value": top1})
    if top5 >= 0.60:
        flags.append({"level": "medium", "issue": "top5_concentration", "value": top5})
    if max_sector >= 0.40:
        flags.append({"level": "medium", "issue": "sector_concentration", "value": max_sector})
    if hhi >= 0.18:
        flags.append({"level": "medium", "issue": "hhi_concentration", "value": hhi})
    return flags


def command_summary(args: argparse.Namespace) -> None:
    rows = read_csv(args.file)
    holdings = normalized_portfolio_rows(
        rows,
        args.code_col,
        args.name_col,
        args.weight_col,
        args.value_col,
        args.asset_type_col,
        args.sector_col,
    )
    top_holdings = sorted(
        [{key: row[key] for key in ["code", "name", "weight", "asset_type", "sector"]} for row in holdings],
        key=lambda item: item["weight"],
        reverse=True,
    )
    hhi = sum(row["weight"] ** 2 for row in holdings)
    sector_exposure = aggregate_weight(holdings, "sector")
    output = {
        "method": "local portfolio concentration summary",
        "file": args.file,
        "positions": len(holdings),
        "total_weight": sum(row["weight"] for row in holdings),
        "hhi": hhi,
        "effective_positions": None if hhi == 0 else 1.0 / hhi,
        "top1_weight": top_holdings[0]["weight"] if top_holdings else None,
        "top5_weight": sum(item["weight"] for item in top_holdings[:5]),
        "top_holdings": top_holdings[: args.preview],
        "sector_exposure": sector_exposure,
        "asset_type_exposure": aggregate_weight(holdings, "asset_type"),
        "risk_flags": concentration_flags(top_holdings, sector_exposure, hhi),
        "limitations": [
            "Uses user-provided weights or values; stale prices and missing accounts can distort exposure.",
            "Sector labels are only as reliable as the input file.",
            "This is portfolio diagnostics, not personalized investment advice.",
        ],
    }
    print(json.dumps(output, ensure_ascii=False, indent=2))


def load_fund_holdings(
    rows: list[dict[str, str]],
    fund_col: str,
    holding_col: str,
    holding_name_col: str | None,
    weight_col: str,
    sector_col: str | None,
) -> dict[str, list[dict[str, Any]]]:
    require_columns(rows, [fund_col, holding_col, weight_col])
    by_fund: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        weight = normalize_weight(parse_float(row.get(weight_col)) or 0.0)
        fund_code = str(row.get(fund_col, "")).strip()
        holding_code = str(row.get(holding_col, "")).strip()
        if not fund_code or not holding_code or weight <= 0:
            continue
        by_fund[fund_code].append(
            {
                "holding_code": holding_code,
                "holding_name": str(row.get(holding_name_col, holding_code)).strip()
                if holding_name_col
                else holding_code,
                "holding_weight": weight,
                "sector": str(row.get(sector_col, "unknown")).strip() if sector_col else "unknown",
            }
        )
    return by_fund


def command_fund_overlap(args: argparse.Namespace) -> None:
    portfolio = normalized_portfolio_rows(
        read_csv(args.portfolio_file),
        args.portfolio_code_col,
        args.portfolio_name_col,
        args.portfolio_weight_col,
        args.portfolio_value_col,
        args.portfolio_asset_type_col,
        args.portfolio_sector_col,
    )
    fund_holdings = load_fund_holdings(
        read_csv(args.fund_holdings_file),
        args.fund_col,
        args.holding_col,
        args.holding_name_col,
        args.holding_weight_col,
        args.holding_sector_col,
    )

    lookthrough: dict[str, dict[str, Any]] = {}
    missing_fund_holdings = []
    for item in portfolio:
        is_fund = args.fund_asset_type.lower() in item["asset_type"].lower() if item["asset_type"] else False
        if is_fund:
            holdings = fund_holdings.get(item["code"])
            if not holdings:
                missing_fund_holdings.append(item["code"])
                continue
            for holding in holdings:
                code = holding["holding_code"]
                exposure = item["weight"] * holding["holding_weight"]
                target = lookthrough.setdefault(
                    code,
                    {
                        "holding_code": code,
                        "holding_name": holding["holding_name"],
                        "sector": holding["sector"],
                        "lookthrough_weight": 0.0,
                        "sources": [],
                    },
                )
                target["lookthrough_weight"] += exposure
                target["sources"].append({"source": item["code"], "weight": exposure})
        else:
            target = lookthrough.setdefault(
                item["code"],
                {
                    "holding_code": item["code"],
                    "holding_name": item["name"],
                    "sector": item["sector"],
                    "lookthrough_weight": 0.0,
                    "sources": [],
                },
            )
            target["lookthrough_weight"] += item["weight"]
            target["sources"].append({"source": "direct", "weight": item["weight"]})

    exposures = sorted(lookthrough.values(), key=lambda item: item["lookthrough_weight"], reverse=True)
    overlap_holdings = [
        {
            "holding_code": item["holding_code"],
            "holding_name": item["holding_name"],
            "lookthrough_weight": item["lookthrough_weight"],
            "source_count": len(item["sources"]),
            "sources": item["sources"],
        }
        for item in exposures
        if len(item["sources"]) > 1
    ]
    output = {
        "method": "fund look-through overlap analysis",
        "portfolio_file": args.portfolio_file,
        "fund_holdings_file": args.fund_holdings_file,
        "lookthrough_exposure_sum": sum(item["lookthrough_weight"] for item in exposures),
        "top_lookthrough_exposures": exposures[: args.preview],
        "overlap_holdings": overlap_holdings[: args.preview],
        "fund_pair_overlaps": fund_pair_overlaps(fund_holdings),
        "missing_fund_holdings": missing_fund_holdings,
        "risk_flags": overlap_flags(exposures, overlap_holdings, missing_fund_holdings),
        "limitations": [
            "Fund holdings are disclosed with lag and are not current real-time positions.",
            "Look-through exposure depends on the holding coverage supplied in the fund holdings file.",
            "Direct stocks and fund holdings may use different code formats unless normalized upstream.",
        ],
    }
    print(json.dumps(output, ensure_ascii=False, indent=2))


def fund_pair_overlaps(fund_holdings: dict[str, list[dict[str, Any]]]) -> list[dict[str, Any]]:
    pairs = []
    weights_by_fund = {
        fund: {item["holding_code"]: item["holding_weight"] for item in holdings}
        for fund, holdings in fund_holdings.items()
    }
    for left, right in itertools.combinations(sorted(weights_by_fund), 2):
        left_weights = weights_by_fund[left]
        right_weights = weights_by_fund[right]
        overlap = sum(
            min(left_weights[code], right_weights[code])
            for code in set(left_weights) & set(right_weights)
        )
        pairs.append({"fund_a": left, "fund_b": right, "overlap_weight": overlap})
    return sorted(pairs, key=lambda item: item["overlap_weight"], reverse=True)


def overlap_flags(
    exposures: list[dict[str, Any]], overlap_holdings: list[dict[str, Any]], missing_fund_holdings: list[str]
) -> list[dict[str, Any]]:
    flags = []
    if exposures and exposures[0]["lookthrough_weight"] >= 0.15:
        flags.append(
            {
                "level": "medium",
                "issue": "lookthrough_single_name_concentration",
                "value": exposures[0]["lookthrough_weight"],
            }
        )
    repeated = sum(item["lookthrough_weight"] for item in overlap_holdings)
    if repeated >= 0.25:
        flags.append({"level": "medium", "issue": "overlapping_fund_holdings", "value": repeated})
    if missing_fund_holdings:
        flags.append({"level": "info", "issue": "missing_fund_holdings", "value": len(missing_fund_holdings)})
    return flags


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Local portfolio concentration and fund-overlap diagnostics.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    summary = subparsers.add_parser("summary", help="Summarize portfolio concentration and exposures.")
    summary.add_argument("file")
    summary.add_argument("--code-col", default="code")
    summary.add_argument("--name-col")
    summary.add_argument("--weight-col")
    summary.add_argument("--value-col")
    summary.add_argument("--asset-type-col")
    summary.add_argument("--sector-col")
    summary.add_argument("--preview", type=int, default=10)
    summary.set_defaults(func=command_summary)

    overlap = subparsers.add_parser("fund-overlap", help="Analyze fund look-through holdings and overlaps.")
    overlap.add_argument("portfolio_file")
    overlap.add_argument("fund_holdings_file")
    overlap.add_argument("--portfolio-code-col", default="code")
    overlap.add_argument("--portfolio-name-col")
    overlap.add_argument("--portfolio-weight-col")
    overlap.add_argument("--portfolio-value-col")
    overlap.add_argument("--portfolio-asset-type-col", default="asset_type")
    overlap.add_argument("--portfolio-sector-col")
    overlap.add_argument("--fund-asset-type", default="fund")
    overlap.add_argument("--fund-col", default="fund_code")
    overlap.add_argument("--holding-col", default="holding_code")
    overlap.add_argument("--holding-name-col")
    overlap.add_argument("--holding-weight-col", default="holding_weight")
    overlap.add_argument("--holding-sector-col")
    overlap.add_argument("--preview", type=int, default=10)
    overlap.set_defaults(func=command_fund_overlap)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
