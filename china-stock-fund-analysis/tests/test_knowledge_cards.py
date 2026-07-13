import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "knowledge_cards.py"


def test_knowledge_cards_cli_writes_jsonl(tmp_path):
    source = tmp_path / "note.md"
    output = tmp_path / "cards.jsonl"
    source.write_text("Alpha works only after costs are checked.\n\nUse disclosure dates.", encoding="utf-8")

    subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            str(source),
            "--output",
            str(output),
            "--type",
            "MethodCard",
            "--as-of",
            "2026-07-13",
            "--tag",
            "quant",
        ],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    lines = output.read_text(encoding="utf-8").splitlines()
    card = json.loads(lines[0])

    assert card["type"] == "MethodCard"
    assert card["as_of"] == "2026-07-13"
    assert card["schema_version"]
    assert card["source"]["content_hash"]
    assert card["extraction"]["extractor"] == "knowledge_cards.py"
    assert card["citations"][0]["line_start"] == 1
    assert card["tags"] == ["quant"]
    assert "disclosure dates" in card["text"]
