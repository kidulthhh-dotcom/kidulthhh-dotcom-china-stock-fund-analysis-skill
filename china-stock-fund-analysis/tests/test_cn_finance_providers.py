import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from cn_finance.providers import FixtureProvider, MarketDataRequest, ProviderError, ProviderRouter, filter_rows


class FailingProvider:
    name = "failing"

    def fetch(self, request):
        raise ProviderError("forced failure")


def test_fixture_provider_reads_csv_and_records_source(tmp_path):
    fixture = tmp_path / "stock_history_600519.csv"
    fixture.write_text("日期,代码,收盘\n2024-01-02,600519,100\n", encoding="utf-8-sig")
    provider = FixtureProvider(fixture_dir=str(tmp_path))

    payload = provider.fetch(MarketDataRequest("stock_history", {"code": "600519"}))

    assert payload.rows[0]["代码"] == "600519"
    assert payload.data_cutoff == "2024-01-02"
    assert payload.sources[0].provider == "fixture"


def test_router_marks_fallback_after_provider_failure(tmp_path):
    fixture = tmp_path / "history.csv"
    fixture.write_text("date,symbol,close\n2024-01-02,600519,100\n", encoding="utf-8")
    request = MarketDataRequest("stock_history", {"fixture_path": str(fixture)})
    router = ProviderRouter([FailingProvider(), FixtureProvider()])

    envelope = router.fetch(request).to_dict()

    assert envelope["quality_flags"] == ["fallback"]
    assert envelope["provider_chain"][0]["status"] == "error"
    assert envelope["provider_chain"][1]["status"] == "ok"
    assert envelope["rows"][0]["close"] == "100"


def test_router_returns_error_envelope_when_all_providers_fail():
    envelope = ProviderRouter([FailingProvider()]).fetch(MarketDataRequest("stock_history", {})).to_dict()

    assert "error" in envelope["quality_flags"]
    assert "unverifiable" in envelope["quality_flags"]
    assert envelope["rows"] == []


def test_fixture_provider_falls_back_to_kind_all_file(tmp_path):
    fixture = tmp_path / "trade_calendar_all.csv"
    fixture.write_text("date,is_open\n2024-01-02,1\n", encoding="utf-8")
    provider = FixtureProvider(fixture_dir=str(tmp_path))

    payload = provider.fetch(MarketDataRequest("trade_calendar", {}))

    assert payload.rows[0]["is_open"] == "1"
    assert payload.data_cutoff == "2024-01-02"


def test_filter_rows_supports_code_and_keyword():
    rows = [
        {"代码": "600519", "公告标题": "年度报告"},
        {"代码": "000001", "公告标题": "分红公告"},
    ]

    filtered = filter_rows(rows, code="600519", keyword="年度")

    assert filtered == [{"代码": "600519", "公告标题": "年度报告"}]


def test_router_applies_filters_after_fixture_provider(tmp_path):
    fixture = tmp_path / "stock_announcements_all.csv"
    fixture.write_text(
        "代码,公告标题\n600519,年度报告\n000001,分红公告\n",
        encoding="utf-8-sig",
    )
    request = MarketDataRequest(
        "stock_announcements",
        {"code": "600519", "keyword": "年度", "fixture_dir": str(tmp_path)},
    )
    router = ProviderRouter([FixtureProvider(fixture_dir=str(tmp_path))])

    envelope = router.fetch(request).to_dict()

    assert envelope["provider_chain"][0]["rows"] == 1
    assert envelope["rows"] == [{"代码": "600519", "公告标题": "年度报告"}]
