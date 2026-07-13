import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "portfolio_analysis.py"


def test_portfolio_summary_flags_concentration(tmp_path):
    holdings = tmp_path / "holdings.csv"
    holdings.write_text(
        "\n".join(
            [
                "code,name,weight,asset_type,sector",
                "600519,贵州茅台,35%,stock,消费",
                "000001,平安银行,25%,stock,金融",
                "510300,沪深300ETF,40%,fund,宽基",
            ]
        ),
        encoding="utf-8",
    )

    result = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "summary",
            str(holdings),
            "--name-col",
            "name",
            "--weight-col",
            "weight",
            "--asset-type-col",
            "asset_type",
            "--sector-col",
            "sector",
        ],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    payload = json.loads(result.stdout)

    assert round(payload["total_weight"], 6) == 1.0
    assert payload["top1_weight"] == 0.4
    assert any(flag["issue"] == "single_position_concentration" for flag in payload["risk_flags"])


def test_fund_overlap_reports_repeated_underlying_exposure(tmp_path):
    portfolio = tmp_path / "portfolio.csv"
    fund_holdings = tmp_path / "fund_holdings.csv"
    portfolio.write_text(
        "\n".join(
            [
                "code,name,weight,asset_type",
                "FUND_A,基金A,50%,fund",
                "FUND_B,基金B,50%,fund",
            ]
        ),
        encoding="utf-8",
    )
    fund_holdings.write_text(
        "\n".join(
            [
                "fund_code,holding_code,holding_name,holding_weight,sector",
                "FUND_A,600519,贵州茅台,20%,消费",
                "FUND_A,000001,平安银行,10%,金融",
                "FUND_B,600519,贵州茅台,30%,消费",
                "FUND_B,300750,宁德时代,10%,电新",
            ]
        ),
        encoding="utf-8",
    )

    result = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "fund-overlap",
            str(portfolio),
            str(fund_holdings),
            "--portfolio-name-col",
            "name",
            "--portfolio-weight-col",
            "weight",
            "--holding-name-col",
            "holding_name",
            "--holding-sector-col",
            "sector",
        ],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    payload = json.loads(result.stdout)

    assert payload["overlap_holdings"][0]["holding_code"] == "600519"
    assert round(payload["overlap_holdings"][0]["lookthrough_weight"], 4) == 0.25
    assert payload["fund_pair_overlaps"][0]["overlap_weight"] == 0.2
    assert any(flag["issue"] == "overlapping_fund_holdings" for flag in payload["risk_flags"])
