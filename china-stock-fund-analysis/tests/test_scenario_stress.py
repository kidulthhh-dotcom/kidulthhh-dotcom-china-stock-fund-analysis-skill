import importlib.util
import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "scenario_stress.py"


def load_scenario_module():
    spec = importlib.util.spec_from_file_location("scenario_stress", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_choose_rule_prefers_code_over_sector_and_asset_type():
    module = load_scenario_module()
    holding = {"code": "600519", "sector": "consumer", "asset_type": "stock"}
    rules = [
        {"match_type": "all", "match_value": "", "shock": -0.01},
        {"match_type": "asset_type", "match_value": "stock", "shock": -0.05},
        {"match_type": "sector", "match_value": "consumer", "shock": -0.10},
        {"match_type": "code", "match_value": "600519", "shock": -0.20},
    ]

    assert module.choose_rule(holding, rules)["shock"] == -0.20


def test_portfolio_cli_outputs_scenario_loss_and_contributors(tmp_path):
    portfolio = tmp_path / "portfolio.csv"
    scenario = tmp_path / "scenario.csv"
    portfolio.write_text(
        "code,name,weight,asset_type,sector\n"
        "600519,贵州茅台,50%,stock,consumer\n"
        "510300,沪深300ETF,30%,etf,broad\n"
        "511880,银华日利,20%,cash,cash\n",
        encoding="utf-8",
    )
    scenario.write_text(
        "scenario,match_type,match_value,shock\n"
        "bear,all,,-2%\n"
        "bear,asset_type,stock,-8%\n"
        "bear,sector,consumer,-15%\n"
        "bear,code,600519,-20%\n"
        "bear,asset_type,etf,-10%\n",
        encoding="utf-8",
    )

    result = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "portfolio",
            str(portfolio),
            str(scenario),
            "--name-col",
            "name",
            "--weight-col",
            "weight",
            "--portfolio-value",
            "100000",
        ],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    payload = json.loads(result.stdout)
    scenario_payload = payload["scenarios"][0]
    issues = {item["issue"] for item in scenario_payload["risk_flags"]}

    assert payload["method"] == "portfolio scenario stress test"
    assert round(scenario_payload["total_impact_pct"], 4) == -0.134
    assert round(scenario_payload["total_impact_amount"], 2) == -13400
    assert scenario_payload["top_contributors"][0]["code"] == "600519"
    assert "large_scenario_loss" in issues
    assert "single_position_loss_contribution" in issues
