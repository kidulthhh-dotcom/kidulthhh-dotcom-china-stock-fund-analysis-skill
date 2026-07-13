#!/usr/bin/env python3
"""Run dependency-free smoke checks for the China finance skill.

This script is a lightweight gate for environments where pytest or live market
data packages are unavailable. It exercises the core bundled scripts with
temporary fixtures and fails fast when a workflow contract breaks.
"""

from __future__ import annotations

import argparse
import compileall
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]


class CheckFailure(RuntimeError):
    pass


def decode_output(data: bytes | None) -> str:
    if not data:
        return ""
    for encoding in ("utf-8", "utf-8-sig", "gb18030"):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", errors="replace")


def run_cmd(args: list[str], cwd: Path = ROOT) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ)
    env.setdefault("PYTHONUTF8", "1")
    result_bytes = subprocess.run(args, cwd=cwd, capture_output=True, env=env)
    result = subprocess.CompletedProcess(
        args=result_bytes.args,
        returncode=result_bytes.returncode,
        stdout=decode_output(result_bytes.stdout),
        stderr=decode_output(result_bytes.stderr),
    )
    if result.returncode != 0:
        raise CheckFailure(
            f"Command failed: {' '.join(args)}\nstdout:\n{result.stdout}\nstderr:\n{result.stderr}"
        )
    return result


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def check_compile() -> dict[str, Any]:
    ok = compileall.compile_dir(ROOT / "scripts", quiet=1) and compileall.compile_dir(ROOT / "tests", quiet=1)
    if not ok:
        raise CheckFailure("Python compilation failed for scripts or tests.")
    return {"name": "compile", "status": "ok"}


def check_strategy(tmp: Path) -> dict[str, Any]:
    strategy = write(
        tmp / "strategy.json",
        json.dumps(
            {
                "name": "quality_topn",
                "universe": {"name": "沪深A股", "filters": ["exclude ST", "exclude suspended"]},
                "rebalance": {"frequency": "monthly", "calendar": "China A-share trading calendar"},
                "signal": {"field": "quality_score", "direction": "higher_is_better"},
                "portfolio": {"rule": "top_n_equal_weight", "top_n": 20},
                "execution": {"price": "next eligible close", "no_buy_limit_up": True},
                "cost_model": {"turnover_cost": 0.001},
                "benchmark": "CSI 300",
                "data_lag": {"fundamentals": "lagged at least one report date"},
            },
            ensure_ascii=False,
        ),
    )
    result = run_cmd([sys.executable, str(ROOT / "scripts" / "quant_research.py"), "validate-strategy", str(strategy)])
    payload = json.loads(result.stdout)
    if payload["name"] != "quality_topn" or payload["cost_model"]["turnover_cost"] != 0.001:
        raise CheckFailure("Strategy validation returned unexpected payload.")
    return {"name": "strategy_contract", "status": "ok"}


def check_quant(tmp: Path) -> dict[str, Any]:
    panel = write(
        tmp / "factor_panel.csv",
        "\n".join(
            [
                "date,symbol,price,quality_score,forward_return",
                "2024-01-01,600001,10,0.9,0.05",
                "2024-01-01,600002,20,0.2,-0.01",
                "2024-01-01,600003,30,0.5,0.02",
                "2024-01-02,600001,10.5,0.7,0.01",
                "2024-01-02,600002,19.8,0.4,0.03",
                "2024-01-02,600003,30.6,0.1,-0.02",
                "2024-01-03,600001,10.6,0.6,0.00",
                "2024-01-03,600002,20.4,0.3,0.00",
                "2024-01-03,600003,30.0,0.2,0.00",
            ]
        )
        + "\n",
    )
    constraints = write(
        tmp / "constraints.csv",
        "\n".join(
            [
                "date,symbol,is_st,suspended,limit_up,limit_down",
                "2024-01-01,600001,false,false,true,false",
                "2024-01-01,600002,false,false,false,false",
                "2024-01-01,600003,false,false,false,false",
                "2024-01-02,600001,false,false,false,false",
                "2024-01-02,600002,false,false,false,false",
                "2024-01-02,600003,false,false,false,false",
            ]
        )
        + "\n",
    )
    backtest = run_cmd(
        [
            sys.executable,
            str(ROOT / "scripts" / "quant_research.py"),
            "topn-backtest",
            str(panel),
            "--signal-col",
            "quality_score",
            "--top-n",
            "2",
            "--constraint-file",
            str(constraints),
            "--st-col",
            "is_st",
            "--suspended-col",
            "suspended",
            "--limit-up-col",
            "limit_up",
            "--limit-down-col",
            "limit_down",
            "--exclude-st",
            "--exclude-suspended",
            "--no-buy-limit-up",
            "--no-sell-limit-down",
        ]
    )
    backtest_payload = json.loads(backtest.stdout)
    excluded = backtest_payload["constraint_summary"]["excluded_counts"]
    if excluded.get("limit_up_no_buy") != 1:
        raise CheckFailure("Backtest did not preserve A-share limit-up constraint summary.")

    factor = run_cmd(
        [
            sys.executable,
            str(ROOT / "scripts" / "quant_research.py"),
            "factor-diagnostics",
            str(panel),
            "--factor-col",
            "quality_score",
            "--return-col",
            "forward_return",
            "--quantiles",
            "3",
            "--min-names",
            "3",
        ]
    )
    factor_payload = json.loads(factor.stdout)
    if factor_payload["periods"] < 2 or "rank_icir" not in factor_payload:
        raise CheckFailure("Factor diagnostics did not produce expected IC metrics.")
    return {"name": "quant_workflow", "status": "ok"}


def check_market_data(tmp: Path) -> dict[str, Any]:
    fixture_dir = tmp / "fixtures"
    fixture_dir.mkdir()
    write(
        fixture_dir / "stock_history_600519.csv",
        "date,code,close\n2024-01-01,600519,100\n2024-01-02,600519,102\n",
    )
    envelope = tmp / "stock_history.envelope.json"
    run_cmd(
        [
            sys.executable,
            str(ROOT / "scripts" / "public_cn_market_data.py"),
            "stock-history",
            "600519",
            "--provider-order",
            "fixture",
            "--fixture-dir",
            str(fixture_dir),
            "--envelope-output",
            str(envelope),
        ]
    )
    payload = load_json(envelope)
    if payload["quality_flags"] != ["ok"] or payload["provider_chain"][0]["provider"] != "fixture":
        raise CheckFailure("Fixture market-data envelope did not preserve provider provenance.")
    return {"name": "market_data_fixture", "status": "ok"}


def check_portfolio(tmp: Path) -> dict[str, Any]:
    holdings = write(
        tmp / "holdings.csv",
        "code,name,weight,asset_type,sector\n510300,沪深300ETF,40%,etf,broad\n159915,创业板ETF,35%,etf,growth\n600519,贵州茅台,25%,stock,consumer\n",
    )
    result = run_cmd(
        [
            sys.executable,
            str(ROOT / "scripts" / "portfolio_analysis.py"),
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
        ]
    )
    payload = json.loads(result.stdout)
    issues = {item["issue"] for item in payload["risk_flags"]}
    if "single_position_concentration" not in issues or payload["positions"] != 3:
        raise CheckFailure("Portfolio summary did not flag expected concentration risk.")
    return {"name": "portfolio_summary", "status": "ok"}


def check_scenario_stress(tmp: Path) -> dict[str, Any]:
    portfolio = write(
        tmp / "scenario_portfolio.csv",
        "\n".join(
            [
                "code,name,weight,asset_type,sector",
                "600519,Kweichow Moutai,50%,stock,consumer",
                "510300,CSI300 ETF,30%,etf,broad",
                "511880,Cash ETF,20%,cash,cash",
            ]
        )
        + "\n",
    )
    scenario = write(
        tmp / "scenario.csv",
        "\n".join(
            [
                "scenario,match_type,match_value,shock",
                "bear,all,,-2%",
                "bear,asset_type,stock,-8%",
                "bear,sector,consumer,-15%",
                "bear,code,600519,-20%",
                "bear,asset_type,etf,-10%",
            ]
        )
        + "\n",
    )
    result = run_cmd(
        [
            sys.executable,
            str(ROOT / "scripts" / "scenario_stress.py"),
            "portfolio",
            str(portfolio),
            str(scenario),
            "--name-col",
            "name",
            "--weight-col",
            "weight",
            "--portfolio-value",
            "100000",
        ]
    )
    payload = json.loads(result.stdout)
    scenario_payload = payload["scenarios"][0]
    issues = {item["issue"] for item in scenario_payload["risk_flags"]}
    if round(scenario_payload["total_impact_pct"], 4) != -0.134 or "large_scenario_loss" not in issues:
        raise CheckFailure("Scenario stress did not preserve expected downside impact.")
    return {"name": "scenario_stress", "status": "ok"}


def check_fundamental_attribution(tmp: Path) -> dict[str, Any]:
    financials = write(
        tmp / "financials.csv",
        "\n".join(
            [
                "period,revenue,net_profit,gross_profit,equity,assets,liabilities,operating_cashflow",
                "2023,1000,120,420,600,1000,500,130",
                "2024,960,90,360,620,1100,820,50",
            ]
        )
        + "\n",
    )
    valuation = write(
        tmp / "valuation.csv",
        "period,pe_ttm,pb,market_cap\n2023,15,3.0,1800\n2024,20,3.2,1900\n",
    )
    result = run_cmd(
        [
            sys.executable,
            str(ROOT / "scripts" / "fundamental_analysis.py"),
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
        ]
    )
    payload = json.loads(result.stdout)
    issues = {item["issue"] for item in payload["risk_flags"]}
    expected = {
        "profit_decline",
        "margin_pressure",
        "weak_cash_conversion",
        "high_leverage",
        "valuation_expansion_without_profit_growth",
    }
    if not expected <= issues:
        raise CheckFailure(f"Fundamental attribution missing issues: {sorted(expected - issues)}")
    return {"name": "fundamental_attribution", "status": "ok"}


def check_watchlist_and_note(tmp: Path) -> dict[str, Any]:
    previous = write(
        tmp / "previous.csv",
        "code,name,asset_type,price,weight,date\n600519,贵州茅台,stock,100,30%,2024-07-01\n000001,华夏成长,fund,1.00,70%,2024-07-01\n",
    )
    current = write(
        tmp / "current.csv",
        "code,name,asset_type,price,weight,date\n600519,贵州茅台,stock,92,45%,2024-07-10\n510300,沪深300ETF,etf,4.00,55%,2024-07-01\n",
    )
    events = write(
        tmp / "events.csv",
        "code,title,date,type\n600519,发布半年度业绩预告,2024-07-09,announcement\n",
    )
    diff = tmp / "watchlist_diff.json"
    run_cmd(
        [
            sys.executable,
            str(ROOT / "scripts" / "watchlist_monitor.py"),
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
            str(diff),
        ]
    )
    diff_payload = load_json(diff)
    issues = {item["issue"] for item in diff_payload["alerts"]}
    expected = {"value_move", "weight_change", "watchlist_event", "new_asset", "removed_asset", "stale_snapshot_date"}
    if not expected <= issues:
        raise CheckFailure(f"Watchlist diff missing issues: {sorted(expected - issues)}")

    note = tmp / "note.md"
    run_cmd(
        [
            sys.executable,
            str(ROOT / "scripts" / "compose_research_note.py"),
            "--title",
            "自选异动复盘",
            "--beginner",
            "--input",
            f"watchlist={diff}",
            "--output",
            str(note),
        ]
    )
    text = note.read_text(encoding="utf-8")
    if "watchlist" not in text or "自选异动提醒" not in text:
        raise CheckFailure("Research note did not include watchlist findings and beginner warning.")
    return {"name": "watchlist_to_note", "status": "ok"}


def check_knowledge_cards(tmp: Path) -> dict[str, Any]:
    source = write(
        tmp / "paper_notes.md",
        "动量因子在短期反转区间可能失效。\n需要使用披露日而不是报告期末日期。\n",
    )
    output = tmp / "cards.jsonl"
    run_cmd(
        [
            sys.executable,
            str(ROOT / "scripts" / "knowledge_cards.py"),
            str(source),
            "--output",
            str(output),
            "--type",
            "MethodCard",
            "--source-kind",
            "PDF",
        ]
    )
    rows = [json.loads(line) for line in output.read_text(encoding="utf-8").splitlines() if line.strip()]
    if not rows or "id" not in rows[0] or "citations" not in rows[0] or "content_hash" not in rows[0].get("source", {}):
        raise CheckFailure("Knowledge-card extraction did not preserve provenance fields.")
    return {"name": "knowledge_cards", "status": "ok"}


def check_handoff_playbook(_: Path) -> dict[str, Any]:
    playbook = (ROOT / "references" / "agent-playbooks.md").read_text(encoding="utf-8")
    required = [
        "5.5 Model Execution and Acceptance Checklist",
        "Capability map",
        "Acceptance gates",
        "scripts/validate_skill.py",
        "scripts/scenario_stress.py",
        "scripts/fundamental_analysis.py",
    ]
    missing = [item for item in required if item not in playbook]
    if missing:
        raise CheckFailure(f"Handoff playbook missing required items: {missing}")
    skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    if "Skill handoff" not in skill or "scripts/validate_skill.py" not in skill:
        raise CheckFailure("SKILL.md does not route handoff/release review to the validation gate.")
    return {"name": "handoff_playbook", "status": "ok"}


def check_agent_metadata(_: Path) -> dict[str, Any]:
    metadata = (ROOT / "agents" / "openai.yaml").read_text(encoding="utf-8")
    required = [
        "中国股票基金分析",
        "组合",
        "量化策略",
        "投资风险",
        "Use $china-stock-fund-analysis",
        "可复现脚本",
    ]
    missing = [item for item in required if item not in metadata]
    if missing:
        raise CheckFailure(f"agents/openai.yaml missing current skill metadata: {missing}")
    return {"name": "agent_metadata", "status": "ok"}


def run_checks(skip_compile: bool = False) -> dict[str, Any]:
    checks = []
    if not skip_compile:
        checks.append(check_compile())
    with tempfile.TemporaryDirectory(prefix="china-skill-check-") as td:
        tmp = Path(td)
        for func in [
            check_strategy,
            check_market_data,
            check_quant,
            check_portfolio,
            check_scenario_stress,
            check_fundamental_attribution,
            check_watchlist_and_note,
            check_knowledge_cards,
            check_handoff_playbook,
            check_agent_metadata,
        ]:
            checks.append(func(tmp))
    return {"status": "ok", "checks": checks}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skip-compile", action="store_true", help="Skip Python compile checks.")
    args = parser.parse_args()

    try:
        payload = run_checks(skip_compile=args.skip_compile)
    except CheckFailure as exc:
        print(json.dumps({"status": "failed", "error": str(exc)}, ensure_ascii=False, indent=2), file=sys.stderr)
        raise SystemExit(1) from exc
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
