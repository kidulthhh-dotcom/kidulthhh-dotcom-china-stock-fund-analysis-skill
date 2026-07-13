import importlib.util
import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "watchlist_monitor.py"


def load_watchlist_module():
    spec = importlib.util.spec_from_file_location("watchlist_monitor", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_snapshot_normalizes_values_weights_and_dates(tmp_path):
    module = load_watchlist_module()
    source = tmp_path / "watchlist.csv"
    source.write_text(
        "code,name,asset_type,price,weight,date\n"
        "600519,贵州茅台,stock,1680,20%,2024-07-12\n"
        "000001,华夏成长,fund,1.25,80%,20240712\n",
        encoding="utf-8",
    )

    assets = module.normalized_assets_from_csv(
        source,
        code_col="code",
        name_col="name",
        asset_type_col="asset_type",
        value_col=None,
        price_col="price",
        nav_col=None,
        weight_col="weight",
        date_col="date",
    )

    assert assets[0]["code"] == "600519"
    assert assets[0]["value"] == 1680
    assert assets[0]["weight"] == 0.2
    assert assets[1]["date"] == "2024-07-12"


def test_diff_cli_flags_moves_events_and_stale_rows(tmp_path):
    previous = tmp_path / "previous.csv"
    current = tmp_path / "current.csv"
    events = tmp_path / "events.csv"
    output = tmp_path / "diff.json"
    previous.write_text(
        "code,name,asset_type,price,weight,date\n"
        "600519,贵州茅台,stock,100,30%,2024-07-01\n"
        "000001,华夏成长,fund,1.00,70%,2024-07-01\n",
        encoding="utf-8",
    )
    current.write_text(
        "code,name,asset_type,price,weight,date\n"
        "600519,贵州茅台,stock,92,45%,2024-07-10\n"
        "510300,沪深300ETF,etf,4.00,55%,2024-07-01\n",
        encoding="utf-8",
    )
    events.write_text(
        "code,title,date,type\n"
        "600519,发布半年度业绩预告,2024-07-09,announcement\n"
        "000001,不在当前自选的旧事件,2024-07-09,announcement\n",
        encoding="utf-8",
    )

    subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "diff",
            str(previous),
            str(current),
            "--name-col",
            "name",
            "--asset-type-col",
            "asset_type",
            "--price-col",
            "price",
            "--weight-col",
            "weight",
            "--date-col",
            "date",
            "--as-of",
            "2024-07-14",
            "--event-file",
            str(events),
            "--event-type-col",
            "type",
            "--output",
            str(output),
        ],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    payload = json.loads(output.read_text(encoding="utf-8"))
    issues = {item["issue"] for item in payload["alerts"]}

    assert payload["method"] == "watchlist snapshot diff"
    assert payload["summary"]["new_assets"] == 1
    assert payload["summary"]["removed_assets"] == 1
    assert "value_move" in issues
    assert "weight_change" in issues
    assert "watchlist_event" in issues
    assert "stale_snapshot_date" in issues
