import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "compose_research_note.py"


def test_compose_research_note_from_portfolio_and_backtest_json(tmp_path):
    portfolio = tmp_path / "portfolio.json"
    backtest = tmp_path / "backtest.json"
    watchlist = tmp_path / "watchlist.json"
    fundamental = tmp_path / "fundamental.json"
    scenario = tmp_path / "scenario.json"
    output = tmp_path / "note.md"
    portfolio.write_text(
        """
{
  "method": "local portfolio concentration summary",
  "positions": 3,
  "top1_weight": 0.4,
  "top5_weight": 1.0,
  "effective_positions": 2.9,
  "top_holdings": [{"code": "510300", "name": "沪深300ETF", "weight": 0.4}],
  "risk_flags": [{"level": "high", "issue": "single_position_concentration", "value": 0.4}],
  "limitations": ["Sector labels are only as reliable as the input file."]
}
""".strip(),
        encoding="utf-8",
    )
    backtest.write_text(
        """
{
  "method": "simple next-period top-N equal-weight backtest",
  "metrics": {"periods": 12, "total_return": 0.12, "max_drawdown": -0.08, "warnings": ["Sample warning."]},
  "average_turnover": 0.35,
  "constraint_summary": {"rules": {"no_buy_limit_up": true}, "excluded_counts": {"limit_up_no_buy": 2}},
  "limitations": ["A-share execution constraints are approximate field-based filters."]
}
""".strip(),
        encoding="utf-8",
    )
    watchlist.write_text(
        """
{
  "method": "watchlist snapshot diff",
  "summary": {"alert_count": 2, "new_assets": 1, "removed_assets": 0, "event_matches": 1},
  "alerts": [
    {"level": "medium", "issue": "value_move", "code": "600519", "name": "贵州茅台", "change_pct": -0.05},
    {"level": "medium", "issue": "watchlist_event", "code": "600519", "title": "发布半年度业绩预告"}
  ],
  "limitations": ["Threshold alerts are screening prompts."]
}
""".strip(),
        encoding="utf-8",
    )
    fundamental.write_text(
        """
{
  "method": "fundamental valuation attribution",
  "latest_period": "2024",
  "latest_metrics": {
    "revenue_growth": -0.04,
    "net_profit_growth": -0.25,
    "net_margin": 0.09375,
    "roe": 0.145,
    "net_margin_change": -0.02625
  },
  "latest_valuation": {"pe_ttm": 20, "pb": 3.2, "market_cap_change": 0.0556},
  "drivers": ["revenue_growth=-4.00%", "net_profit_growth=-25.00%", "pe_change=33.33%"],
  "risk_flags": [{"level": "high", "issue": "profit_decline", "value": -0.25}],
  "beginner_takeaways": ["Net margin fell; the company may be earning less profit from each unit of revenue."],
  "limitations": ["Valuation attribution is descriptive."]
}
""".strip(),
        encoding="utf-8",
    )
    scenario.write_text(
        """
{
  "method": "portfolio scenario stress test",
  "positions": 3,
  "portfolio_value": 100000,
  "scenario_count": 1,
  "scenarios": [
    {
      "scenario": "bear",
      "total_impact_pct": -0.134,
      "total_impact_amount": -13400,
      "risk_flags": [{"level": "high", "issue": "large_scenario_loss", "value": -0.134}],
      "top_contributors": [{"code": "600519", "name": "贵州茅台", "impact_pct": -0.10, "shock": -0.20}]
    }
  ],
  "limitations": ["Scenario shocks are user-defined assumptions and are not forecasts."]
}
""".strip(),
        encoding="utf-8",
    )

    subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--title",
            "组合与回测汇总",
            "--beginner",
            "--input",
            f"portfolio={portfolio}",
            "--input",
            f"backtest={backtest}",
            "--input",
            f"watchlist={watchlist}",
            "--input",
            f"fundamental={fundamental}",
            "--input",
            f"scenario={scenario}",
            "--output",
            str(output),
        ],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    text = output.read_text(encoding="utf-8")

    assert "# 组合与回测汇总" in text
    assert "## 60秒版" in text
    assert "single_position_concentration" in text
    assert "no_buy_limit_up" in text
    assert "value_move" in text or "moved" in text
    assert "发布半年度业绩预告" in text
    assert "profit_decline" in text
    assert "net_profit_growth" in text
    assert "large_scenario_loss" in text
    assert "Top stress contributor" in text
    assert "## 小白解释" in text
    assert "`portfolio`" in text
