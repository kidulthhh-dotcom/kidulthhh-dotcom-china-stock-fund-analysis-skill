import importlib.util
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "validate_skill.py"


def load_validate_module():
    spec = importlib.util.spec_from_file_location("validate_skill", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_validate_skill_smoke_runner_covers_core_checks():
    module = load_validate_module()

    payload = module.run_checks(skip_compile=True)
    names = {item["name"] for item in payload["checks"]}

    assert payload["status"] == "ok"
    assert {
        "strategy_contract",
        "market_data_fixture",
        "quant_workflow",
        "portfolio_summary",
        "scenario_stress",
        "fundamental_attribution",
        "watchlist_to_note",
        "knowledge_cards",
        "handoff_playbook",
        "agent_metadata",
    } <= names
