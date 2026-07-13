import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from cn_finance.contracts import DataEnvelope, ProviderAttempt, QualityFlag, SourceRef, normalize_cn_symbol


def test_data_envelope_records_provider_sources_and_hash():
    attempt = ProviderAttempt.start("fixture").finish("ok", rows=1)
    envelope = DataEnvelope(
        request={"command": "fixture"},
        rows=[{"date": "2024-01-01", "symbol": "600519.SH", "close": 100.0}],
        provider_chain=[attempt],
        sources=[SourceRef(provider="fixture", source_path="fixture.csv", priority="test")],
        data_cutoff="2024-01-01",
        quality_flags=[QualityFlag.OK],
    )

    payload = json.loads(envelope.to_json())

    assert payload["schema_version"]
    assert payload["provider_chain"][0]["rows"] == 1
    assert payload["sources"][0]["provider"] == "fixture"
    assert payload["quality_flags"] == ["ok"]
    assert payload["raw_hash"]


def test_normalize_cn_symbol_adds_exchange_suffix():
    assert normalize_cn_symbol("600519") == "600519.SH"
    assert normalize_cn_symbol("000001") == "000001.SZ"
    assert normalize_cn_symbol("bj430047") == "430047.BJ"
