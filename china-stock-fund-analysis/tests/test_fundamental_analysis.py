import importlib.util
import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "fundamental_analysis.py"


def load_fundamental_module():
    spec = importlib.util.spec_from_file_location("fundamental_analysis", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_parse_float_supports_percent_and_empty_values():
    module = load_fundamental_module()

    assert module.parse_float("12.5%") == 0.125
    assert module.parse_float("1,234.5") == 1234.5
    assert module.parse_float("--") is None


def test_company_cli_flags_fundamental_and_valuation_risks(tmp_path):
    financials = tmp_path / "financials.csv"
    valuation = tmp_path / "valuation.csv"
    financials.write_text(
        "period,revenue,net_profit,gross_profit,equity,assets,liabilities,operating_cashflow\n"
        "2023,1000,120,420,600,1000,500,130\n"
        "2024,960,90,360,620,1100,820,50\n",
        encoding="utf-8",
    )
    valuation.write_text(
        "period,pe_ttm,pb,market_cap\n"
        "2023,15,3.0,1800\n"
        "2024,20,3.2,1900\n",
        encoding="utf-8",
    )

    result = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "company",
            str(financials),
            "--valuation-file",
            str(valuation),
            "--gross-profit-col",
            "gross_profit",
            "--equity-col",
            "equity",
            "--assets-col",
            "assets",
            "--liabilities-col",
            "liabilities",
            "--operating-cashflow-col",
            "operating_cashflow",
        ],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    payload = json.loads(result.stdout)
    issues = {item["issue"] for item in payload["risk_flags"]}

    assert payload["method"] == "fundamental valuation attribution"
    assert payload["latest_period"] == "2024"
    assert round(payload["latest_metrics"]["net_profit_growth"], 4) == -0.25
    assert "profit_decline" in issues
    assert "margin_pressure" in issues
    assert "weak_cash_conversion" in issues
    assert "high_leverage" in issues
    assert "valuation_expansion_without_profit_growth" in issues
    assert payload["beginner_takeaways"]
