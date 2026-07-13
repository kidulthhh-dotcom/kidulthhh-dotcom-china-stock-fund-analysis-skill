"""Dependency-free quant utilities for public-data research scripts."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
import math
from typing import Any, Iterable


@dataclass(frozen=True)
class ReturnSummary:
    periods: int
    total_return: float
    annualized_return: float | None
    annualized_volatility: float | None
    max_drawdown: float
    sharpe_like: float | None
    positive_period_ratio: float | None
    years: float | None
    annualization_method: str
    warnings: list[str]

    def to_dict(self) -> dict[str, Any]:
        return {
            "periods": self.periods,
            "total_return": self.total_return,
            "annualized_return": self.annualized_return,
            "annualized_volatility": self.annualized_volatility,
            "max_drawdown": self.max_drawdown,
            "sharpe_like": self.sharpe_like,
            "positive_period_ratio": self.positive_period_ratio,
            "years": self.years,
            "annualization_method": self.annualization_method,
            "warnings": self.warnings,
        }


def parse_iso_date(value: str) -> date | None:
    text = value.strip()
    for fmt in ("%Y-%m-%d", "%Y%m%d", "%Y/%m/%d"):
        try:
            if fmt == "%Y-%m-%d":
                return date.fromisoformat(text)
            from datetime import datetime

            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    return None


def infer_years(dates: Iterable[str], periods: int, periods_per_year: int) -> tuple[float, str]:
    parsed = [item for item in (parse_iso_date(value) for value in dates) if item is not None]
    if len(parsed) >= 2:
        days = max((max(parsed) - min(parsed)).days, 1)
        return days / 365.25, "calendar_days"
    return max(periods / periods_per_year, 1 / periods_per_year), "period_count"


def max_drawdown(values: list[float]) -> float:
    if not values:
        return 0.0
    peak = values[0]
    worst = 0.0
    for value in values:
        peak = max(peak, value)
        if peak:
            worst = min(worst, value / peak - 1.0)
    return worst


def summarize_returns(
    returns: list[float],
    periods_per_year: int = 252,
    dates: list[str] | None = None,
    risk_free: float = 0.0,
) -> ReturnSummary:
    if not returns:
        return ReturnSummary(0, 0.0, None, None, 0.0, None, None, None, "none", [])

    equity = [1.0]
    for ret in returns:
        equity.append(equity[-1] * (1.0 + ret))
    total_return = equity[-1] - 1.0
    years, method = infer_years(dates or [], len(returns), periods_per_year)
    annualized_return = (1.0 + total_return) ** (1.0 / years) - 1.0
    mean_return = sum(returns) / len(returns)
    variance = sum((ret - mean_return) ** 2 for ret in returns) / max(len(returns) - 1, 1)
    volatility = math.sqrt(variance) * math.sqrt(periods_per_year)
    sharpe_like = None if volatility == 0 else (annualized_return - risk_free) / volatility
    positive_ratio = sum(1 for ret in returns if ret > 0) / len(returns)
    warnings = []
    if years < 0.25:
        warnings.append("Sample is shorter than one quarter; annualized return is unstable and easy to overread.")
    return ReturnSummary(
        periods=len(returns),
        total_return=total_return,
        annualized_return=annualized_return,
        annualized_volatility=volatility,
        max_drawdown=max_drawdown(equity),
        sharpe_like=sharpe_like,
        positive_period_ratio=positive_ratio,
        years=years,
        annualization_method=method,
        warnings=warnings,
    )


def correlation(xs: list[float], ys: list[float]) -> float | None:
    if len(xs) != len(ys) or len(xs) < 2:
        return None
    x_mean = sum(xs) / len(xs)
    y_mean = sum(ys) / len(ys)
    x_var = sum((x - x_mean) ** 2 for x in xs)
    y_var = sum((y - y_mean) ** 2 for y in ys)
    if x_var == 0 or y_var == 0:
        return None
    cov = sum((x - x_mean) * (y - y_mean) for x, y in zip(xs, ys))
    return cov / math.sqrt(x_var * y_var)


def mean(values: list[float]) -> float | None:
    return sum(values) / len(values) if values else None


def sample_std(values: list[float]) -> float | None:
    if len(values) < 2:
        return None
    avg = sum(values) / len(values)
    return math.sqrt(sum((value - avg) ** 2 for value in values) / (len(values) - 1))
