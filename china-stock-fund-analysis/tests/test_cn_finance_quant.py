import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from cn_finance.quant import summarize_returns
from cn_finance.strategy import StrategySpec


def test_summarize_returns_prefers_calendar_date_annualization():
    summary = summarize_returns(
        [0.01, 0.02],
        periods_per_year=252,
        dates=["2024-01-31", "2024-02-29"],
    ).to_dict()

    assert summary["annualization_method"] == "calendar_days"
    assert summary["years"] is not None
    assert summary["years"] > 0.07
    assert summary["warnings"]


def test_strategy_spec_reports_missing_safety_contracts():
    spec = StrategySpec.from_dict(
        {
            "name": "quality_topn",
            "universe": {"type": "csv"},
            "signal": {"field": "quality"},
            "rebalance": {"frequency": "monthly"},
            "portfolio": {"rule": "top_n", "n": 20},
            "execution": {},
            "cost_model": {},
        }
    )

    warnings = spec.warnings()

    assert any("data_lag" in warning for warning in warnings)
    assert any("benchmark" in warning for warning in warnings)
