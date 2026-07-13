#!/usr/bin/env python3
"""Watchlist snapshot and change-monitor helpers.

The helpers are dependency-free and work with user-provided CSV files or prior
JSON snapshots. They are meant for investor-facing review loops: what changed,
what needs verification, and what is merely a data limitation.
"""

from __future__ import annotations

import argparse
import csv
from datetime import date, datetime
import json
from pathlib import Path
from typing import Any


EMPTY_VALUES = {"", "-", "--", "nan", "none", "null", "None", "NULL"}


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


def normalize_weight(value: float | None) -> float | None:
    if value is None:
        return None
    return value / 100.0 if value > 1.5 else value


def parse_date(value: Any) -> date | None:
    if value is None:
        return None
    text = str(value).strip()
    if text in EMPTY_VALUES:
        return None
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%Y%m%d", "%Y.%m.%d"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    return None


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def require_columns(rows: list[dict[str, str]], columns: list[str]) -> None:
    if not rows:
        raise SystemExit("CSV has no rows.")
    available = set(rows[0].keys())
    missing = [column for column in columns if column and column not in available]
    if missing:
        raise SystemExit(f"Missing column(s) {missing}. Available columns: {sorted(available)}")


def normalized_assets_from_csv(
    path: Path,
    code_col: str,
    name_col: str | None,
    asset_type_col: str | None,
    value_col: str | None,
    price_col: str | None,
    nav_col: str | None,
    weight_col: str | None,
    date_col: str | None,
) -> list[dict[str, Any]]:
    rows = read_csv(path)
    require_columns(rows, [code_col])
    for column in [name_col, asset_type_col, value_col, price_col, nav_col, weight_col, date_col]:
        if column:
            require_columns(rows, [column])

    assets = []
    for row in rows:
        code = str(row.get(code_col, "")).strip()
        if not code:
            continue
        value = parse_float(row.get(value_col)) if value_col else None
        if value is None and price_col:
            value = parse_float(row.get(price_col))
        if value is None and nav_col:
            value = parse_float(row.get(nav_col))
        assets.append(
            {
                "code": code,
                "name": str(row.get(name_col, code)).strip() if name_col else code,
                "asset_type": str(row.get(asset_type_col, "unknown")).strip() if asset_type_col else "unknown",
                "value": value,
                "weight": normalize_weight(parse_float(row.get(weight_col))) if weight_col else None,
                "date": parse_date(row.get(date_col)).isoformat() if date_col and parse_date(row.get(date_col)) else None,
                "raw": row,
            }
        )
    return assets


def load_snapshot(path: Path, args: argparse.Namespace) -> dict[str, Any]:
    if path.suffix.lower() == ".json":
        payload = json.loads(path.read_text(encoding="utf-8-sig"))
        if isinstance(payload, dict) and "assets" in payload:
            return payload
        if isinstance(payload, list):
            return {"method": "external watchlist snapshot", "file": str(path), "assets": payload}
        raise SystemExit(f"JSON snapshot must contain an assets list: {path}")

    assets = normalized_assets_from_csv(
        path,
        args.code_col,
        args.name_col,
        args.asset_type_col,
        args.value_col,
        args.price_col,
        args.nav_col,
        args.weight_col,
        args.date_col,
    )
    return build_snapshot(str(path), assets, args.as_of)


def build_snapshot(file: str, assets: list[dict[str, Any]], as_of: str | None) -> dict[str, Any]:
    as_of_value = as_of or date.today().isoformat()
    return {
        "method": "watchlist snapshot",
        "schema_version": "1.0",
        "file": file,
        "as_of": as_of_value,
        "asset_count": len(assets),
        "assets": assets,
        "limitations": [
            "Snapshot values depend on the user-provided file or upstream data pull.",
            "A snapshot is a review aid, not a trading signal or personalized investment advice.",
        ],
    }


def index_assets(snapshot: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {str(item.get("code", "")).strip(): item for item in snapshot.get("assets", []) if item.get("code")}


def pct_change(current: float | None, previous: float | None) -> float | None:
    if current is None or previous is None or previous == 0:
        return None
    return current / previous - 1.0


def event_rows(path: Path, code_col: str, title_col: str, date_col: str | None, type_col: str | None) -> list[dict[str, Any]]:
    rows = read_csv(path)
    require_columns(rows, [code_col, title_col])
    if date_col:
        require_columns(rows, [date_col])
    if type_col:
        require_columns(rows, [type_col])
    events = []
    for row in rows:
        code = str(row.get(code_col, "")).strip()
        title = str(row.get(title_col, "")).strip()
        if not code or not title:
            continue
        parsed = parse_date(row.get(date_col)) if date_col else None
        events.append(
            {
                "code": code,
                "title": title,
                "date": parsed.isoformat() if parsed else None,
                "event_type": str(row.get(type_col, "event")).strip() if type_col else "event",
                "raw": row,
            }
        )
    return events


def event_matches(
    events: list[dict[str, Any]],
    current_codes: set[str],
    as_of_value: date,
    lookback_days: int,
) -> list[dict[str, Any]]:
    matched = []
    for item in events:
        if item["code"] not in current_codes:
            continue
        event_date = parse_date(item.get("date"))
        if event_date and (as_of_value - event_date).days > lookback_days:
            continue
        matched.append(item)
    return matched


def stale_assets(current: dict[str, dict[str, Any]], as_of_value: date, max_age_days: int) -> list[dict[str, Any]]:
    stale = []
    for code, asset in sorted(current.items()):
        item_date = parse_date(asset.get("date"))
        if item_date is None:
            continue
        age = (as_of_value - item_date).days
        if age > max_age_days:
            stale.append({"code": code, "name": asset.get("name", code), "date": item_date.isoformat(), "age_days": age})
    return stale


def build_alerts(
    current: dict[str, dict[str, Any]],
    previous: dict[str, dict[str, Any]],
    events: list[dict[str, Any]],
    stale: list[dict[str, Any]],
    price_threshold: float,
    weight_threshold: float,
) -> list[dict[str, Any]]:
    alerts: list[dict[str, Any]] = []
    for code in sorted(set(current) - set(previous)):
        alerts.append({"level": "info", "issue": "new_asset", "code": code, "name": current[code].get("name", code)})
    for code in sorted(set(previous) - set(current)):
        alerts.append({"level": "info", "issue": "removed_asset", "code": code, "name": previous[code].get("name", code)})

    for code in sorted(set(current) & set(previous)):
        now = current[code]
        before = previous[code]
        value_change = pct_change(now.get("value"), before.get("value"))
        if value_change is not None and abs(value_change) >= price_threshold:
            level = "high" if abs(value_change) >= price_threshold * 2 else "medium"
            alerts.append(
                {
                    "level": level,
                    "issue": "value_move",
                    "code": code,
                    "name": now.get("name", code),
                    "previous_value": before.get("value"),
                    "current_value": now.get("value"),
                    "change_pct": value_change,
                }
            )
        weight_change = None
        if now.get("weight") is not None and before.get("weight") is not None:
            weight_change = float(now["weight"]) - float(before["weight"])
        if weight_change is not None and abs(weight_change) >= weight_threshold:
            alerts.append(
                {
                    "level": "medium",
                    "issue": "weight_change",
                    "code": code,
                    "name": now.get("name", code),
                    "previous_weight": before.get("weight"),
                    "current_weight": now.get("weight"),
                    "change": weight_change,
                }
            )

    for item in events:
        alerts.append(
            {
                "level": "medium",
                "issue": "watchlist_event",
                "code": item["code"],
                "title": item["title"],
                "date": item.get("date"),
                "event_type": item.get("event_type"),
            }
        )
    for item in stale:
        alerts.append({"level": "info", "issue": "stale_snapshot_date", **item})
    return alerts


def command_snapshot(args: argparse.Namespace) -> None:
    snapshot = load_snapshot(Path(args.file), args)
    snapshot["method"] = "watchlist snapshot"
    write_json(snapshot, args.output)


def command_diff(args: argparse.Namespace) -> None:
    current_snapshot = load_snapshot(Path(args.current_file), args)
    previous_snapshot = load_snapshot(Path(args.previous_file), args)
    current = index_assets(current_snapshot)
    previous = index_assets(previous_snapshot)
    as_of_value = parse_date(args.as_of) or date.today()

    events = []
    if args.event_file:
        events = event_matches(
            event_rows(Path(args.event_file), args.event_code_col, args.event_title_col, args.event_date_col, args.event_type_col),
            set(current),
            as_of_value,
            args.event_lookback_days,
        )
    stale = stale_assets(current, as_of_value, args.max_age_days)
    alerts = build_alerts(current, previous, events, stale, args.value_threshold, args.weight_threshold)

    output = {
        "method": "watchlist snapshot diff",
        "schema_version": "1.0",
        "as_of": as_of_value.isoformat(),
        "current_file": args.current_file,
        "previous_file": args.previous_file,
        "current_count": len(current),
        "previous_count": len(previous),
        "summary": {
            "alert_count": len(alerts),
            "new_assets": len(set(current) - set(previous)),
            "removed_assets": len(set(previous) - set(current)),
            "event_matches": len(events),
            "stale_assets": len(stale),
        },
        "alerts": alerts,
        "limitations": [
            "Threshold alerts are screening prompts; verify prices, NAVs, announcements, and fund disclosures before acting.",
            "Event matching is code-based and may miss name changes, fund share-class differences, or inconsistent ticker formats.",
            "This output does not assess personal suitability, tax impact, liquidity needs, or trade execution feasibility.",
        ],
    }
    write_json(output, args.output)


def write_json(payload: dict[str, Any], output: str | None) -> None:
    text = json.dumps(payload, ensure_ascii=False, indent=2)
    if output:
        path = Path(output)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text + "\n", encoding="utf-8")
        print(path.resolve())
    else:
        print(text)


def add_snapshot_columns(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--code-col", default="code")
    parser.add_argument("--name-col")
    parser.add_argument("--asset-type-col")
    parser.add_argument("--value-col", help="Generic value column. Prefer price/nav-specific columns when clearer.")
    parser.add_argument("--price-col")
    parser.add_argument("--nav-col")
    parser.add_argument("--weight-col")
    parser.add_argument("--date-col")
    parser.add_argument("--as-of")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Create and compare investor watchlist snapshots.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    snapshot = subparsers.add_parser("snapshot", help="Normalize a watchlist CSV or JSON into a snapshot.")
    snapshot.add_argument("file")
    snapshot.add_argument("--output")
    add_snapshot_columns(snapshot)
    snapshot.set_defaults(func=command_snapshot)

    diff = subparsers.add_parser("diff", help="Compare current and previous watchlist snapshots.")
    diff.add_argument("previous_file")
    diff.add_argument("current_file")
    diff.add_argument("--output")
    add_snapshot_columns(diff)
    diff.add_argument("--value-threshold", type=float, default=0.03)
    diff.add_argument("--weight-threshold", type=float, default=0.05)
    diff.add_argument("--max-age-days", type=int, default=7)
    diff.add_argument("--event-file")
    diff.add_argument("--event-code-col", default="code")
    diff.add_argument("--event-title-col", default="title")
    diff.add_argument("--event-date-col", default="date")
    diff.add_argument("--event-type-col")
    diff.add_argument("--event-lookback-days", type=int, default=14)
    diff.set_defaults(func=command_diff)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
