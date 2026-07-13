#!/usr/bin/env python3
"""Compose script JSON outputs into a readable Markdown research note."""

from __future__ import annotations

import argparse
from datetime import date
import json
from pathlib import Path
from typing import Any


def load_inputs(items: list[str]) -> list[dict[str, Any]]:
    loaded = []
    for item in items:
        if "=" in item:
            label, path_text = item.split("=", 1)
        else:
            path_text = item
            label = Path(path_text).stem
        path = Path(path_text)
        payload = json.loads(path.read_text(encoding="utf-8-sig"))
        loaded.append({"label": label.strip() or path.stem, "path": str(path), "payload": payload})
    return loaded


def fmt(value: Any, percent: bool = False) -> str:
    if value is None:
        return "-"
    if isinstance(value, float):
        return f"{value:.2%}" if percent else f"{value:.4g}"
    return str(value)


def bullet(text: str) -> str:
    return f"- {text}"


def detect_kind(payload: dict[str, Any]) -> str:
    method = str(payload.get("method", "")).lower()
    if "portfolio concentration" in method:
        return "portfolio_summary"
    if "fund look-through" in method:
        return "fund_overlap"
    if "top-n" in method or "backtest" in method:
        return "quant_backtest"
    if "factor diagnostics" in method:
        return "factor_diagnostics"
    if "watchlist snapshot diff" in method:
        return "watchlist_diff"
    if "fundamental valuation attribution" in method:
        return "fundamental_attribution"
    if "portfolio scenario stress test" in method:
        return "scenario_stress"
    if "schema_version" in payload and "provider_chain" in payload and "rows" in payload:
        return "data_envelope"
    return "generic"


def summarize_payload(label: str, payload: dict[str, Any]) -> dict[str, list[str]]:
    kind = detect_kind(payload)
    if kind == "portfolio_summary":
        return summarize_portfolio(label, payload)
    if kind == "fund_overlap":
        return summarize_fund_overlap(label, payload)
    if kind == "quant_backtest":
        return summarize_backtest(label, payload)
    if kind == "factor_diagnostics":
        return summarize_factor(label, payload)
    if kind == "watchlist_diff":
        return summarize_watchlist_diff(label, payload)
    if kind == "fundamental_attribution":
        return summarize_fundamental_attribution(label, payload)
    if kind == "scenario_stress":
        return summarize_scenario_stress(label, payload)
    if kind == "data_envelope":
        return summarize_data_envelope(label, payload)
    return summarize_generic(label, payload)


def summarize_portfolio(label: str, payload: dict[str, Any]) -> dict[str, list[str]]:
    findings = [
        f"{label}: positions={payload.get('positions', '-')}, top1={fmt(payload.get('top1_weight'), True)}, top5={fmt(payload.get('top5_weight'), True)}, effective_positions={fmt(payload.get('effective_positions'))}.",
    ]
    if payload.get("top_holdings"):
        top = payload["top_holdings"][0]
        findings.append(f"Largest holding is {top.get('name', top.get('code'))} at {fmt(top.get('weight'), True)}.")
    risks = [flag_line(flag) for flag in payload.get("risk_flags", [])]
    methods = [payload.get("method", "portfolio concentration summary")]
    limitations = list(payload.get("limitations", []))
    return {"findings": findings, "risks": risks, "methods": methods, "limitations": limitations}


def summarize_fund_overlap(label: str, payload: dict[str, Any]) -> dict[str, list[str]]:
    findings = [
        f"{label}: look-through exposure covered {fmt(payload.get('lookthrough_exposure_sum'), True)} of the portfolio/fund sleeve.",
    ]
    overlaps = payload.get("overlap_holdings", [])
    if overlaps:
        first = overlaps[0]
        findings.append(
            f"Most repeated underlying holding is {first.get('holding_name', first.get('holding_code'))} at {fmt(first.get('lookthrough_weight'), True)} across {first.get('source_count', '-')} sources."
        )
    risks = [flag_line(flag) for flag in payload.get("risk_flags", [])]
    if payload.get("missing_fund_holdings"):
        risks.append(f"Missing fund holdings for: {', '.join(payload['missing_fund_holdings'])}.")
    methods = [payload.get("method", "fund look-through overlap analysis")]
    limitations = list(payload.get("limitations", []))
    return {"findings": findings, "risks": risks, "methods": methods, "limitations": limitations}


def summarize_backtest(label: str, payload: dict[str, Any]) -> dict[str, list[str]]:
    metrics = payload.get("metrics", {})
    findings = [
        f"{label}: total_return={fmt(metrics.get('total_return'), True)}, max_drawdown={fmt(metrics.get('max_drawdown'), True)}, periods={metrics.get('periods', '-')}.",
    ]
    if payload.get("average_turnover") is not None:
        findings.append(f"Average turnover was {fmt(payload.get('average_turnover'), True)}.")
    constraint = payload.get("constraint_summary", {})
    risks = []
    if constraint:
        risks.append(
            f"Execution constraints used: {json.dumps(constraint.get('rules', {}), ensure_ascii=False, default=str)}."
        )
        if constraint.get("excluded_counts"):
            risks.append(f"Excluded rows: {json.dumps(constraint['excluded_counts'], ensure_ascii=False, default=str)}.")
        if constraint.get("forced_hold_counts"):
            risks.append(f"Forced holds: {json.dumps(constraint['forced_hold_counts'], ensure_ascii=False, default=str)}.")
    risks.extend(list(metrics.get("warnings", [])))
    methods = [payload.get("method", "top-N backtest")]
    limitations = list(payload.get("limitations", []))
    return {"findings": findings, "risks": risks, "methods": methods, "limitations": limitations}


def summarize_factor(label: str, payload: dict[str, Any]) -> dict[str, list[str]]:
    findings = [
        f"{label}: mean_rank_ic={fmt(payload.get('mean_rank_ic'))}, rank_icir={fmt(payload.get('rank_icir'))}, coverage={fmt(payload.get('coverage_ratio'), True)}.",
    ]
    risks = []
    if payload.get("monotonic_period_ratio") is not None:
        risks.append(f"Monotonic period ratio: {fmt(payload.get('monotonic_period_ratio'), True)}.")
    methods = [payload.get("method", "factor diagnostics")]
    limitations = list(payload.get("limitations", []))
    return {"findings": findings, "risks": risks, "methods": methods, "limitations": limitations}


def summarize_watchlist_diff(label: str, payload: dict[str, Any]) -> dict[str, list[str]]:
    summary = payload.get("summary", {})
    findings = [
        f"{label}: alerts={summary.get('alert_count', '-')}, new_assets={summary.get('new_assets', '-')}, removed_assets={summary.get('removed_assets', '-')}, event_matches={summary.get('event_matches', '-')}."
    ]
    risks = []
    for alert in payload.get("alerts", [])[:12]:
        issue = alert.get("issue", "watchlist_alert")
        code = alert.get("code", "-")
        name = alert.get("name") or alert.get("title") or code
        if issue == "value_move":
            risks.append(f"{alert.get('level', 'info')}: {code} {name} moved {fmt(alert.get('change_pct'), True)}.")
        elif issue == "weight_change":
            risks.append(f"{alert.get('level', 'info')}: {code} {name} weight changed by {fmt(alert.get('change'), True)}.")
        elif issue == "watchlist_event":
            risks.append(f"{alert.get('level', 'info')}: {code} event - {alert.get('title', '-')}.")
        else:
            risks.append(f"{alert.get('level', 'info')}: {issue} - {code} {name}.")
    methods = [payload.get("method", "watchlist snapshot diff")]
    limitations = list(payload.get("limitations", []))
    return {"findings": findings, "risks": risks, "methods": methods, "limitations": limitations}


def summarize_fundamental_attribution(label: str, payload: dict[str, Any]) -> dict[str, list[str]]:
    latest = payload.get("latest_metrics", {})
    valuation = payload.get("latest_valuation") or {}
    findings = [
        f"{label}: period={payload.get('latest_period', '-')}, revenue_growth={fmt(latest.get('revenue_growth'), True)}, net_profit_growth={fmt(latest.get('net_profit_growth'), True)}, net_margin={fmt(latest.get('net_margin'), True)}, roe={fmt(latest.get('roe'), True)}."
    ]
    if valuation:
        findings.append(
            f"{label}: pe_ttm={fmt(valuation.get('pe_ttm'))}, pb={fmt(valuation.get('pb'))}, market_cap_change={fmt(valuation.get('market_cap_change'), True)}."
        )
    if payload.get("drivers"):
        findings.append(f"{label}: drivers={'; '.join(payload['drivers'])}.")
    risks = [flag_line(flag) for flag in payload.get("risk_flags", [])]
    risks.extend(list(payload.get("beginner_takeaways", [])))
    methods = [payload.get("method", "fundamental valuation attribution")]
    limitations = list(payload.get("limitations", []))
    return {"findings": findings, "risks": risks, "methods": methods, "limitations": limitations}


def summarize_scenario_stress(label: str, payload: dict[str, Any]) -> dict[str, list[str]]:
    scenarios = payload.get("scenarios", [])
    findings = [
        f"{label}: scenarios={payload.get('scenario_count', len(scenarios))}, positions={payload.get('positions', '-')}, portfolio_value={fmt(payload.get('portfolio_value'))}."
    ]
    risks = []
    for scenario in scenarios[:5]:
        findings.append(
            f"{label}/{scenario.get('scenario', '-')}: total_impact={fmt(scenario.get('total_impact_pct'), True)}, amount={fmt(scenario.get('total_impact_amount'))}."
        )
        for flag in scenario.get("risk_flags", []):
            risks.append(flag_line(flag))
        top = scenario.get("top_contributors", [])
        if top:
            first = top[0]
            risks.append(
                f"Top stress contributor: {first.get('code', '-')} {first.get('name', '')} impact={fmt(first.get('impact_pct'), True)} shock={fmt(first.get('shock'), True)}."
            )
    methods = [payload.get("method", "portfolio scenario stress test")]
    limitations = list(payload.get("limitations", []))
    return {"findings": findings, "risks": risks, "methods": methods, "limitations": limitations}


def summarize_data_envelope(label: str, payload: dict[str, Any]) -> dict[str, list[str]]:
    request = payload.get("request", {})
    findings = [
        f"{label}: rows={len(payload.get('rows', []))}, data_cutoff={payload.get('data_cutoff', '-')}, request={request}.",
    ]
    risks = []
    if payload.get("quality_flags"):
        risks.append(f"Quality flags: {', '.join(payload['quality_flags'])}.")
    risks.extend(list(payload.get("warnings", [])))
    providers = [
        f"{item.get('provider')}:{item.get('status')} rows={item.get('rows')}"
        for item in payload.get("provider_chain", [])
    ]
    methods = [f"Provider chain: {', '.join(providers)}" if providers else "Data envelope"]
    limitations = []
    return {"findings": findings, "risks": risks, "methods": methods, "limitations": limitations}


def summarize_generic(label: str, payload: dict[str, Any]) -> dict[str, list[str]]:
    return {
        "findings": [f"{label}: unrecognized JSON payload with keys: {', '.join(sorted(payload)[:12])}."],
        "risks": [],
        "methods": ["Generic JSON payload included for appendix review."],
        "limitations": ["No domain-specific summarizer matched this payload."],
    }


def flag_line(flag: dict[str, Any]) -> str:
    return f"{flag.get('level', 'info')}: {flag.get('issue', 'risk_flag')} = {fmt(flag.get('value'), True) if isinstance(flag.get('value'), float) else flag.get('value', '-')}"


def compose_markdown(title: str, inputs: list[dict[str, Any]], beginner: bool) -> str:
    aggregated = {"findings": [], "risks": [], "methods": [], "limitations": []}
    appendix = []
    for item in inputs:
        summary = summarize_payload(item["label"], item["payload"])
        for key in aggregated:
            aggregated[key].extend(summary.get(key, []))
        appendix.append(f"- `{item['label']}`: `{item['path']}`")

    lines = [
        f"# {title}",
        "",
        f"- 生成日期：{date.today().isoformat()}",
        "- 用途：研究复核材料，不是投资建议、收益承诺或个性化买卖指令。",
        "",
        "## 60秒版",
        "",
    ]
    if aggregated["findings"]:
        lines.extend(bullet(item) for item in aggregated["findings"][:5])
    else:
        lines.append("- 暂无可自动提炼的结论。")

    lines += ["", "## 主要发现", ""]
    lines.extend(bullet(item) for item in aggregated["findings"])
    lines += ["", "## 风险与限制", ""]
    risk_items = aggregated["risks"] + aggregated["limitations"]
    lines.extend(bullet(item) for item in risk_items or ["暂无风险项；仍需人工复核数据来源、口径和适当性。"])

    if beginner:
        lines += [
            "",
            "## 小白解释",
            "",
            "- 如果多个指标都指向“集中”，意思不是一定会亏，而是组合的结果更容易被少数资产或同一类风险决定。",
            "- 如果回测结果很好，但样本短、约束少或数据滞后，先把它当作线索，不要当作可直接执行的策略。",
            "- 基金穿透结果依赖披露的持仓，基金经理可能已经调仓，所以它更像“最近一次公开画像”。",
            "- 自选异动提醒只是“需要复核”的清单，不是买卖信号；先核对行情、公告原文、除权分红和数据日期。",
            "- 基本面归因要拆开看：收入、利润率、现金流和估值倍数可能朝不同方向变化，不能只看一个利润增速下结论。",
            "- 情景压力测试是假设题，不是预测；它的价值是帮你提前知道“如果坏事发生，大概哪里最疼”。",
        ]

    lines += ["", "## 方法与复现", ""]
    lines.extend(bullet(item) for item in aggregated["methods"])
    lines += ["", "## 输入文件", ""]
    lines.extend(appendix)
    lines += [
        "",
        "## 下一步检查",
        "",
        "- 核对输入文件日期、字段口径和是否覆盖全部账户。",
        "- 对关键结论回到原始公告、基金定期报告或公开行情源复核。",
        "- 如涉及个人配置决策，补充投资期限、流动性需求、风险承受能力和现有持仓约束。",
    ]
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--title", default="投资研究汇总")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--beginner", action="store_true", help="Add a beginner-friendly explanation layer.")
    parser.add_argument("--input", action="append", required=True, help="JSON input as label=path or plain path.")
    args = parser.parse_args()

    inputs = load_inputs(args.input)
    text = compose_markdown(args.title, inputs, args.beginner)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(text, encoding="utf-8")
    print(args.output.resolve())


if __name__ == "__main__":
    main()
