"""Provider routing for public China market data.

The router keeps source failures visible and returns a DataEnvelope even when a
fallback provider is used. Live providers remain optional; fixture inputs make
the same contract testable offline.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass, field
import json
from pathlib import Path
import inspect
from typing import Any, Protocol

from .contracts import DataEnvelope, ProviderAttempt, QualityFlag, SourceRef, stable_hash


class ProviderError(Exception):
    """Raised when a provider cannot satisfy a request."""


@dataclass(frozen=True)
class MarketDataRequest:
    kind: str
    params: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return {"kind": self.kind, "params": self.params}


@dataclass(frozen=True)
class ProviderPayload:
    rows: list[dict[str, Any]]
    sources: list[SourceRef]
    data_cutoff: str | None = None
    warnings: list[str] = field(default_factory=list)


class Provider(Protocol):
    name: str

    def fetch(self, request: MarketDataRequest) -> ProviderPayload:
        ...


class FixtureProvider:
    name = "fixture"

    def __init__(self, fixture_dir: str | None = None) -> None:
        self.fixture_dir = Path(fixture_dir) if fixture_dir else None

    def fetch(self, request: MarketDataRequest) -> ProviderPayload:
        path = self._resolve_path(request)
        rows = read_rows(path)
        if not rows:
            raise ProviderError(f"Fixture file has no rows: {path}")
        source = SourceRef(
            provider=self.name,
            source_path=str(path),
            content_hash=stable_hash(rows),
            priority="fixture",
        )
        return ProviderPayload(
            rows=rows,
            sources=[source],
            data_cutoff=infer_data_cutoff(rows),
            warnings=["Fixture provider is for offline tests or user-supplied files, not a live market source."],
        )

    def _resolve_path(self, request: MarketDataRequest) -> Path:
        explicit = request.params.get("fixture_path")
        if explicit:
            path = Path(str(explicit))
        elif self.fixture_dir:
            code = str(request.params.get("code", "all"))
            date_value = str(request.params.get("date", "all"))
            path = self.fixture_dir / f"{request.kind}_{code}.csv"
            if not path.is_file():
                path = self.fixture_dir / f"{request.kind}_{date_value}.csv"
            if not path.is_file():
                path = self.fixture_dir / f"{request.kind}_all.csv"
        else:
            raise ProviderError("fixture provider requires fixture_path or fixture_dir")
        if not path.is_file():
            raise ProviderError(f"Fixture file not found: {path}")
        return path


class AkshareProvider:
    name = "akshare"

    def fetch(self, request: MarketDataRequest) -> ProviderPayload:
        ak = load_akshare()
        rows = self._fetch_rows(ak, request)
        if not rows:
            raise ProviderError(f"AKShare returned no rows for {request.kind}")
        source = SourceRef(provider=self.name, priority="convenience")
        return ProviderPayload(
            rows=rows,
            sources=[source],
            data_cutoff=infer_data_cutoff(rows),
            warnings=["AKShare is a convenience wrapper; verify important figures against primary public disclosures."],
        )

    def _fetch_rows(self, ak: Any, request: MarketDataRequest) -> list[dict[str, Any]]:
        params = request.params
        if request.kind == "stock_history":
            code = normalize_six_digit_code(str(params.get("code", "")))
            func = require_ak_function(ak, "stock_zh_a_hist")
            frame = func(
                symbol=code,
                period=params.get("period", "daily"),
                start_date=params.get("start", "20240101"),
                end_date=params.get("end", "20241231"),
                adjust=params.get("adjust", ""),
            )
            return frame_to_rows(frame)
        if request.kind == "stock_spot":
            code = normalize_six_digit_code(str(params.get("code", "")))
            func = require_ak_function(ak, "stock_zh_a_spot_em")
            rows = frame_to_rows(func())
            return filter_rows_by_code(rows, code)
        if request.kind == "stock_info":
            code = normalize_six_digit_code(str(params.get("code", "")))
            func = require_ak_function(ak, "stock_individual_info_em")
            return frame_to_rows(func(symbol=code))
        if request.kind == "stock_financial_indicator":
            code = normalize_six_digit_code(str(params.get("code", "")))
            func = require_ak_function(ak, "stock_financial_analysis_indicator")
            return frame_to_rows(func(symbol=code, start_year=params.get("start_year", "2020")))
        if request.kind == "fund_nav":
            code = normalize_six_digit_code(str(params.get("code", "")))
            func = require_ak_function(ak, "fund_open_fund_info_em")
            return frame_to_rows(func(symbol=code, indicator=params.get("indicator", "单位净值走势")))
        if request.kind == "trade_calendar":
            func = require_ak_function(ak, "tool_trade_date_hist_sina")
            return frame_to_rows(func())
        if request.kind == "stock_risk_warning":
            func = require_ak_function(ak, "stock_zh_a_st_em")
            rows = frame_to_rows(func())
            code = params.get("code")
            return filter_rows_by_code(rows, normalize_six_digit_code(str(code))) if code else rows
        if request.kind == "stock_announcements":
            func = require_ak_function(ak, "stock_notice_report")
            rows = frame_to_rows(
                call_first_supported(
                    func,
                    [
                        {"symbol": params.get("category", "全部"), "date": params.get("date", "")},
                        {"report_type": params.get("category", "全部"), "recent_page": params.get("page", "1")},
                        {"symbol": params.get("category", "全部")},
                        {},
                    ],
                )
            )
            return filter_rows(rows, code=params.get("code"), keyword=params.get("keyword"))
        if request.kind == "fund_holdings":
            code = normalize_six_digit_code(str(params.get("code", "")))
            func = require_ak_function(ak, "fund_portfolio_hold_em")
            return frame_to_rows(
                call_first_supported(
                    func,
                    [
                        {"symbol": code, "date": str(params.get("year", ""))},
                        {"symbol": code},
                    ],
                )
            )
        if request.kind == "market_activity":
            func = require_ak_function(ak, "stock_market_activity_legu")
            return frame_to_rows(func())
        if request.kind == "limit_up_pool":
            func = require_ak_function(ak, "stock_zt_pool_em")
            return frame_to_rows(
                call_first_supported(
                    func,
                    [
                        {"date": params.get("date")},
                        {},
                    ],
                )
            )
        raise ProviderError(f"AKShare provider does not support request kind: {request.kind}")


class ProviderRouter:
    def __init__(self, providers: list[Provider]) -> None:
        self.providers = providers

    def fetch(self, request: MarketDataRequest) -> DataEnvelope:
        attempts: list[ProviderAttempt] = []
        warnings: list[str] = []
        for provider in self.providers:
            started = ProviderAttempt.start(provider.name)
            try:
                payload = provider.fetch(request)
            except Exception as exc:
                attempts.append(started.finish("error", message=str(exc)))
                warnings.append(f"{provider.name} failed: {exc}")
                continue
            rows = apply_request_filters(request, payload.rows)
            attempts.append(started.finish("ok", rows=len(rows)))
            quality = [QualityFlag.OK] if len(attempts) == 1 else [QualityFlag.FALLBACK]
            return DataEnvelope(
                request=request.to_dict(),
                rows=rows,
                provider_chain=attempts,
                sources=payload.sources,
                data_cutoff=payload.data_cutoff,
                quality_flags=quality,
                warnings=warnings + payload.warnings,
            )
        return DataEnvelope(
            request=request.to_dict(),
            rows=[],
            provider_chain=attempts,
            sources=[],
            data_cutoff=None,
            quality_flags=[QualityFlag.ERROR, QualityFlag.UNVERIFIABLE],
            warnings=warnings or ["No provider was configured."],
        )


def build_router(provider_order: str, fixture_dir: str | None = None) -> ProviderRouter:
    providers: list[Provider] = []
    for name in [item.strip().lower() for item in provider_order.split(",") if item.strip()]:
        if name == "fixture":
            providers.append(FixtureProvider(fixture_dir=fixture_dir))
        elif name == "akshare":
            providers.append(AkshareProvider())
        else:
            raise ValueError(f"Unknown provider: {name}")
    return ProviderRouter(providers)


def read_rows(path: Path) -> list[dict[str, Any]]:
    suffix = path.suffix.lower()
    if suffix == ".json":
        payload = json.loads(path.read_text(encoding="utf-8-sig"))
        if isinstance(payload, dict) and isinstance(payload.get("rows"), list):
            return list(payload["rows"])
        if isinstance(payload, list):
            return list(payload)
        raise ProviderError("JSON fixture must be a list or an object with a rows list.")
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def frame_to_rows(frame: Any) -> list[dict[str, Any]]:
    if hasattr(frame, "to_dict"):
        return list(frame.to_dict(orient="records"))
    if isinstance(frame, list):
        return list(frame)
    raise ProviderError("Provider returned an unsupported frame type.")


def filter_rows_by_code(rows: list[dict[str, Any]], code: str) -> list[dict[str, Any]]:
    code_keys = {"代码", "证券代码", "code", "symbol"}
    for key in rows[0].keys() if rows else []:
        if str(key).lower() in {item.lower() for item in code_keys}:
            return [row for row in rows if str(row.get(key, "")).zfill(6) == code]
    return rows


def filter_rows(rows: list[dict[str, Any]], code: Any = None, keyword: Any = None) -> list[dict[str, Any]]:
    filtered = rows
    if code:
        filtered = filter_rows_by_code(filtered, normalize_six_digit_code(str(code)))
    if keyword:
        text = str(keyword)
        filtered = [row for row in filtered if text in json.dumps(row, ensure_ascii=False, default=str)]
    return filtered


def apply_request_filters(request: MarketDataRequest, rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if request.kind in {"stock_announcements", "stock_risk_warning"}:
        return filter_rows(rows, code=request.params.get("code"), keyword=request.params.get("keyword"))
    return rows


def call_first_supported(func: Any, attempts: list[dict[str, Any]]) -> Any:
    last_error: Exception | None = None
    for params in attempts:
        clean_params = {key: value for key, value in params.items() if value not in (None, "")}
        try:
            signature = inspect.signature(func)
        except (TypeError, ValueError):
            supported = clean_params
        else:
            accepts_kwargs = any(
                parameter.kind == inspect.Parameter.VAR_KEYWORD
                for parameter in signature.parameters.values()
            )
            supported = clean_params if accepts_kwargs else {
                key: value for key, value in clean_params.items() if key in signature.parameters
            }
        try:
            return func(**supported)
        except Exception as exc:
            last_error = exc
    raise ProviderError(str(last_error) if last_error else "No provider call signature was attempted.")


def infer_data_cutoff(rows: list[dict[str, Any]]) -> str | None:
    candidates: list[str] = []
    for row in rows:
        for key, value in row.items():
            lowered = str(key).lower()
            if "date" in lowered or "日期" in str(key) or "时间" in str(key):
                text = str(value).strip()
                if text:
                    candidates.append(text)
    return max(candidates) if candidates else None


def load_akshare() -> Any:
    try:
        import akshare as ak  # type: ignore
    except ImportError as exc:
        raise ProviderError(
            "AKShare is not installed. Install it in the active Python environment with: pip install akshare"
        ) from exc
    return ak


def require_ak_function(ak: Any, name: str) -> Any:
    func = getattr(ak, name, None)
    if func is None:
        raise ProviderError(f"AKShare function {name} is not available in this version.")
    return func


def normalize_six_digit_code(code: str) -> str:
    digits = "".join(ch for ch in code if ch.isdigit())
    if len(digits) != 6:
        raise ProviderError(f"Expected a six-digit China security/fund code, got: {code}")
    return digits
