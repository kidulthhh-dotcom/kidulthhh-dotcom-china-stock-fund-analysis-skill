#!/usr/bin/env python3
"""Dependency-free portfolio scenario stress testing.

Use local portfolio CSV files and simple scenario CSV files to translate
abstract risks into approximate portfolio impact. The output is a review aid,
not a trading signal, VaR model, or personalized suitability assessment.
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path
from typing import Any


EMPTY_VALUES = {"", "-", "--", "nan", "None", "none", "NULL", "null"}
MATCH_PRIORITY = {"code": 3, "sector": 2, "asset_type": 1, "all": 0}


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


def normalize_weight(value: float) -> float:
    return value / 100.0 if value > 1.5 else value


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


def normalized_holdings(
    rows: list[dict[str, str]],
    code_col: str,
    name_col: str | None,
    weight_col: str | None,
    value_col: str | None,
    asset_type_col: str | None,
    sector_col: str | None,
) -> list[dict[str, Any]]:
    require_columns(rows, [code_col])
    for column in [name_col, weight_col, value_col, asset_type_col, sector_col]:
        if column:
            require_columns(rows, [column])

    raw_weights = []
    raw_values = []
    if value_col:
        raw_values = [parse_float(row.get(value_col)) or 0.0 for row in rows]
        total_value = sum(value for value in raw_values if value > 0)
        raw_weights = [value / total_value if total_value else 0.0 for value in raw_values]
    elif weight_col:
        raw_weights = [normalize_weight(parse_float(row.get(weight_col)) or 0.0) for row in rows]
    else:
        raw_weights = [1.0 / len(rows)] * len(rows)
    total_weight = sum(raw_weights)
    weights = [weight / total_weight for weight in raw_weights] if total_weight else raw_weights

    holdings = []
    for index, (row, weight) in enumerate(zip(rows, weights)):
        code = str(row.get(code_col, "")).strip()
        holdings.append(
            {
                "code": code,
                "name": str(row.get(name_col, code)).strip() if name_col else code,
                "weight": weight,
                "value": raw_values[index] if raw_values else None,
                "asset_type": str(row.get(asset_type_col, "unknown")).strip() if asset_type_col else "unknown",
                "sector": str(row.get(sector_col, "unknown")).strip() if sector_col else "unknown",
            }
        )
    return holdings


def load_scenarios(rows: list[dict[str, str]], args: argparse.Namespace) -> dict[str, list[dict[str, Any]]]:
    require_columns(rows, [args.match_type_col, args.shock_col])
    if args.match_value_col:
        require_columns(rows, [args.match_value_col])
    if args.scenario_col:
        require_columns(rows, [args.scenario_col])

    scenarios: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        match_type = str(row.get(args.match_type_col, "")).strip().lower()
        if match_type not in MATCH_PRIORITY:
            raise SystemExit(f"Unsupported match_type {match_type!r}; use code, sector, asset_type, or all.")
        shock = parse_float(row.get(args.shock_col))
        if shock is None:
            continue
        scenario_name = str(row.get(args.scenario_col, "scenario")).strip() if args.scenario_col else "scenario"
        scenarios[scenario_name or "scenario"].append(
            {
                "match_type": match_type,
                "match_value": str(row.get(args.match_value_col, "")).strip() if args.match_value_col else "",
                "shock": shock,
                "label": str(row.get(args.label_col, "")).strip() if args.label_col else "",
            }
        )
    return scenarios


def matches(holding: dict[str, Any], rule: dict[str, Any]) -> bool:
    match_type = rule["match_type"]
    value = str(rule.get("match_value", "")).strip()
    if match_type == "all":
        return True
    return str(holding.get(match_type, "")).strip() == value


def choose_rule(holding: dict[str, Any], rules: list[dict[str, Any]]) -> dict[str, Any] | None:
    matched = [rule for rule in rules if matches(holding, rule)]
    if not matched:
        return None
    return sorted(matched, key=lambda item: MATCH_PRIORITY[item["match_type"]], reverse=True)[0]


def evaluate_scenario(name: str, holdings: list[dict[str, Any]], rules: list[dict[str, Any]], portfolio_value: float | None) -> dict[str, Any]:
    impacted = []
    for holding in holdings:
        rule = choose_rule(holding, rules)
        shock = rule["shock"] if rule else 0.0
        impact_pct = holding["weight"] * shock
        impact_amount = impact_pct * portfolio_value if portfolio_value is not None else None
        impacted.append(
            {
                "code": holding["code"],
                "name": holding["name"],
                "weight": holding["weight"],
                "asset_type": holding["asset_type"],
                "sector": holding["sector"],
                "shock": shock,
                "impact_pct": impact_pct,
                "impact_amount": impact_amount,
                "matched_rule": rule,
            }
        )
    total_impact_pct = sum(item["impact_pct"] for item in impacted)
    total_impact_amount = total_impact_pct * portfolio_value if portfolio_value is not None else None
    contributors = sorted(impacted, key=lambda item: abs(item["impact_pct"]), reverse=True)
    return {
        "scenario": name,
        "total_impact_pct": total_impact_pct,
        "total_impact_amount": total_impact_amount,
        "impacted_positions": contributors,
        "top_contributors": contributors[:10],
        "risk_flags": scenario_flags(total_impact_pct, contributors),
    }


def scenario_flags(total_impact_pct: float, contributors: list[dict[str, Any]]) -> list[dict[str, Any]]:
    flags = []
    if total_impact_pct <= -0.10:
        flags.append({"level": "high", "issue": "large_scenario_loss", "value": total_impact_pct})
    elif total_impact_pct <= -0.05:
        flags.append({"level": "medium", "issue": "moderate_scenario_loss", "value": total_impact_pct})
    loss_contributors = [item for item in contributors if item["impact_pct"] < 0]
    total_loss = abs(sum(item["impact_pct"] for item in loss_contributors))
    if loss_contributors and total_loss:
        share = abs(loss_contributors[0]["impact_pct"]) / total_loss
        if share >= 0.40:
            flags.append(
                {
                    "level": "medium",
                    "issue": "single_position_loss_contribution",
                    "code": loss_contributors[0]["code"],
                    "value": share,
                }
            )
    return flags


def command_portfolio(args: argparse.Namespace) -> None:
    holdings = normalized_holdings(
        read_csv(args.portfolio_file),
        args.code_col,
        args.name_col,
        args.weight_col,
        args.value_col,
        args.asset_type_col,
        args.sector_col,
    )
    portfolio_value = args.portfolio_value
    if portfolio_value is None:
        values = [item["value"] for item in holdings if item.get("value") is not None]
        portfolio_value = sum(values) if values else None
    scenarios = load_scenarios(read_csv(args.scenario_file), args)
    results = [evaluate_scenario(name, holdings, rules, portfolio_value) for name, rules in sorted(scenarios.items())]
    output = {
        "method": "portfolio scenario stress test",
        "portfolio_file": args.portfolio_file,
        "scenario_file": args.scenario_file,
        "portfolio_value": portfolio_value,
        "positions": len(holdings),
        "scenario_count": len(results),
        "scenarios": results,
        "limitations": [
            "Scenario shocks are user-defined assumptions and are not forecasts.",
            "Impacts are linear approximations and do not model liquidity, correlation breakdown, trading halts, fees, taxes, or path dependency.",
            "Use this as a risk conversation aid, not as a personalized buy/sell instruction.",
        ],
    }
    print(json.dumps(output, ensure_ascii=False, indent=2))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run portfolio scenario stress tests from local CSV files.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    portfolio = subparsers.add_parser("portfolio", help="Apply scenario shocks to a local portfolio CSV.")
    portfolio.add_argument("portfolio_file")
    portfolio.add_argument("scenario_file")
    portfolio.add_argument("--code-col", default="code")
    portfolio.add_argument("--name-col")
    portfolio.add_argument("--weight-col")
    portfolio.add_argument("--value-col")
    portfolio.add_argument("--asset-type-col", default="asset_type")
    portfolio.add_argument("--sector-col", default="sector")
    portfolio.add_argument("--portfolio-value", type=float)
    portfolio.add_argument("--scenario-col", default="scenario")
    portfolio.add_argument("--match-type-col", default="match_type")
    portfolio.add_argument("--match-value-col", default="match_value")
    portfolio.add_argument("--shock-col", default="shock")
    portfolio.add_argument("--label-col")
    portfolio.set_defaults(func=command_portfolio)
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
