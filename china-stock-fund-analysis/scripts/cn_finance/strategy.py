"""Minimal strategy specification contract.

Use JSON by default to avoid adding parser dependencies. YAML can be supported
later if the active environment already provides PyYAML.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import json
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class StrategySpec:
    name: str
    universe: dict[str, Any]
    signal: dict[str, Any]
    rebalance: dict[str, Any]
    portfolio: dict[str, Any]
    execution: dict[str, Any]
    cost_model: dict[str, Any]
    benchmark: str | None = None
    data_lag: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "StrategySpec":
        required = ["name", "universe", "signal", "rebalance", "portfolio", "execution", "cost_model"]
        missing = [key for key in required if key not in payload]
        if missing:
            raise ValueError(f"Strategy spec missing required field(s): {missing}")
        return cls(
            name=str(payload["name"]),
            universe=dict(payload["universe"]),
            signal=dict(payload["signal"]),
            rebalance=dict(payload["rebalance"]),
            portfolio=dict(payload["portfolio"]),
            execution=dict(payload["execution"]),
            cost_model=dict(payload["cost_model"]),
            benchmark=payload.get("benchmark"),
            data_lag=dict(payload.get("data_lag", {})),
        )

    @classmethod
    def from_json_file(cls, path: str | Path) -> "StrategySpec":
        payload = json.loads(Path(path).read_text(encoding="utf-8-sig"))
        if not isinstance(payload, dict):
            raise ValueError("Strategy spec must be a JSON object.")
        return cls.from_dict(payload)

    def warnings(self) -> list[str]:
        warnings: list[str] = []
        if not self.data_lag:
            warnings.append("data_lag is empty; fundamentals or filings may be look-ahead biased.")
        if "price" not in self.execution:
            warnings.append("execution.price is not set; assume next eligible close/open only after review.")
        if "turnover_cost" not in self.cost_model:
            warnings.append("cost_model.turnover_cost is not set; cost sensitivity is required before interpretation.")
        if not self.benchmark:
            warnings.append("benchmark is not set; excess return and tracking metrics will be incomplete.")
        return warnings

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "universe": self.universe,
            "signal": self.signal,
            "rebalance": self.rebalance,
            "portfolio": self.portfolio,
            "execution": self.execution,
            "cost_model": self.cost_model,
            "benchmark": self.benchmark,
            "data_lag": self.data_lag,
            "warnings": self.warnings(),
        }
