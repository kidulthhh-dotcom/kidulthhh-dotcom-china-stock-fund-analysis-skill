import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "quant_research.py"


def test_topn_backtest_cli_runs_on_small_panel(tmp_path):
    panel = tmp_path / "panel.csv"
    panel.write_text(
        "\n".join(
            [
                "date,symbol,price,signal",
                "2024-01-01,000001,10,1",
                "2024-01-01,000002,10,2",
                "2024-01-02,000001,11,1",
                "2024-01-02,000002,9,3",
                "2024-01-03,000001,12,1",
                "2024-01-03,000002,10,2",
            ]
        ),
        encoding="utf-8",
    )

    result = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "topn-backtest",
            str(panel),
            "--top-n",
            "1",
            "--cost",
            "0",
        ],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    payload = json.loads(result.stdout)

    assert payload["top_n"] == 1
    assert payload["metrics"]["periods"] == 2
    assert payload["period_selections"][0]["holdings"] == ["000002"]


def test_factor_diagnostics_cli_runs_on_small_panel(tmp_path):
    panel = tmp_path / "factor.csv"
    panel.write_text(
        "\n".join(
            [
                "date,symbol,factor,forward_return",
                "2024-01-01,000001,1,0.01",
                "2024-01-01,000002,2,0.02",
                "2024-01-01,000003,3,0.03",
                "2024-01-02,000001,1,0.03",
                "2024-01-02,000002,2,0.02",
                "2024-01-02,000003,3,0.01",
            ]
        ),
        encoding="utf-8",
    )

    result = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "factor-diagnostics",
            str(panel),
            "--quantiles",
            "3",
            "--min-names",
            "3",
        ],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    payload = json.loads(result.stdout)

    assert payload["method"] == "cross-sectional factor diagnostics"
    assert payload["periods"] == 2
    assert payload["coverage_ratio"] == 1.0
    assert "icir" in payload


def test_topn_backtest_uses_aligned_next_market_date(tmp_path):
    panel = tmp_path / "panel_with_gap.csv"
    panel.write_text(
        "\n".join(
            [
                "date,symbol,price,signal",
                "2024-01-01,000001,10,2",
                "2024-01-01,000002,10,1",
                "2024-01-02,000002,11,1",
                "2024-01-03,000001,20,2",
                "2024-01-03,000002,12,1",
            ]
        ),
        encoding="utf-8",
    )

    result = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "topn-backtest",
            str(panel),
            "--top-n",
            "1",
            "--cost",
            "0",
        ],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    payload = json.loads(result.stdout)

    assert payload["metrics"]["periods"] == 2
    assert payload["period_selections"][0]["holdings"] == ["000002"]
    assert payload["period_selections"][1]["holdings"] == ["000002"]


def test_topn_backtest_can_skip_limit_up_buys(tmp_path):
    panel = tmp_path / "limit_up.csv"
    panel.write_text(
        "\n".join(
            [
                "date,symbol,price,signal,limit_up",
                "2024-01-01,000001,10,10,1",
                "2024-01-01,000002,10,5,0",
                "2024-01-02,000001,11,10,0",
                "2024-01-02,000002,12,5,0",
            ]
        ),
        encoding="utf-8",
    )

    result = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "topn-backtest",
            str(panel),
            "--top-n",
            "1",
            "--cost",
            "0",
            "--limit-up-col",
            "limit_up",
            "--no-buy-limit-up",
        ],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    payload = json.loads(result.stdout)

    assert payload["period_selections"][0]["holdings"] == ["000002"]
    assert payload["constraint_summary"]["excluded_counts"]["limit_up_no_buy"] == 1


def test_topn_backtest_can_force_hold_on_limit_down(tmp_path):
    panel = tmp_path / "limit_down.csv"
    panel.write_text(
        "\n".join(
            [
                "date,symbol,price,signal,limit_down",
                "2024-01-01,000001,10,10,0",
                "2024-01-01,000002,10,1,0",
                "2024-01-02,000001,9,1,1",
                "2024-01-02,000002,12,10,0",
                "2024-01-03,000001,8,1,0",
                "2024-01-03,000002,13,10,0",
            ]
        ),
        encoding="utf-8",
    )

    result = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "topn-backtest",
            str(panel),
            "--top-n",
            "1",
            "--cost",
            "0",
            "--limit-down-col",
            "limit_down",
            "--no-sell-limit-down",
            "--preview-periods",
            "3",
        ],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    payload = json.loads(result.stdout)

    assert payload["period_selections"][0]["holdings"] == ["000001"]
    assert payload["period_selections"][1]["holdings"] == ["000001", "000002"]
    assert payload["period_selections"][1]["forced_holds"] == {"000001": "limit_down_no_sell"}
    assert payload["constraint_summary"]["forced_hold_counts"]["limit_down_no_sell"] == 1


def test_topn_backtest_can_use_external_constraint_file(tmp_path):
    panel = tmp_path / "panel.csv"
    constraints = tmp_path / "constraints.csv"
    panel.write_text(
        "\n".join(
            [
                "date,symbol,price,signal",
                "2024-01-01,000001,10,10",
                "2024-01-01,000002,10,5",
                "2024-01-02,000001,11,10",
                "2024-01-02,000002,12,5",
            ]
        ),
        encoding="utf-8",
    )
    constraints.write_text(
        "\n".join(
            [
                "date,symbol,eligible",
                "2024-01-01,000001,0",
                "2024-01-01,000002,1",
            ]
        ),
        encoding="utf-8",
    )

    result = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "topn-backtest",
            str(panel),
            "--top-n",
            "1",
            "--cost",
            "0",
            "--constraint-file",
            str(constraints),
            "--eligible-col",
            "eligible",
        ],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    payload = json.loads(result.stdout)

    assert payload["period_selections"][0]["holdings"] == ["000002"]
    assert payload["constraint_summary"]["constraint_file"] == str(constraints)
    assert payload["constraint_summary"]["excluded_counts"]["not_eligible"] == 1
