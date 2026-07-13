from china_stock_fund_analysis_imports import load_public_data_module


mod = load_public_data_module()


def test_parse_float_handles_percent_and_empty_values():
    assert mod.parse_float("12.5%") == 0.125
    assert mod.parse_float("1,234.50") == 1234.5
    assert mod.parse_float("--") is None


def test_calculate_risk_metrics_basic_series():
    series = [("2024-01-01", 100.0), ("2024-01-02", 110.0), ("2024-01-03", 104.5)]
    metrics = mod.calculate_risk_metrics(series, periods_per_year=252, risk_free=0.02)

    assert metrics["start_date"] == "2024-01-01"
    assert metrics["end_date"] == "2024-01-03"
    assert metrics["observations"] == 3
    assert round(metrics["total_return"], 4) == 0.045
    assert metrics["max_drawdown"] < 0
    assert metrics["risk_free_assumption"] == 0.02
    assert metrics["annualization_method"] == "calendar_days"


def test_write_envelope_records_request_and_hash(tmp_path):
    class FakeFrame:
        def to_dict(self, orient):
            assert orient == "records"
            return [{"日期": "2024-01-02", "代码": "600519", "收盘": 100.0}]

    output = tmp_path / "envelope.json"

    mod.write_envelope(FakeFrame(), str(output), {"command": "stock-history"})

    text = output.read_text(encoding="utf-8")
    assert '"request": {' in text
    assert '"quality_flags": [' in text
    assert '"raw_hash":' in text


def test_request_params_excludes_output_controls():
    class Args:
        code = "600519"
        output = "out.csv"
        rows = 5
        envelope_output = "out.json"
        provider_order = "fixture"
        fixture_dir = "fixtures"
        fixture_path = "stock.csv"
        func = object()

    params = mod.request_params(Args())

    assert params == {"code": "600519", "fixture_path": "stock.csv"}
