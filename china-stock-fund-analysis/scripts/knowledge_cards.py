#!/usr/bin/env python3
"""Create simple provenance-preserving knowledge cards from local text files."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import date
from pathlib import Path


def chunk_text(text: str, max_chars: int) -> list[dict]:
    paragraphs = [
        {"line": index, "text": part.strip()}
        for index, part in enumerate(text.splitlines(), 1)
        if part.strip()
    ]
    chunks: list[dict] = []
    current = ""
    start_line = None
    end_line = None
    for paragraph in paragraphs:
        candidate = f"{current}\n{paragraph['text']}".strip() if current else paragraph["text"]
        if len(candidate) <= max_chars:
            current = candidate
            start_line = paragraph["line"] if start_line is None else start_line
            end_line = paragraph["line"]
            continue
        if current:
            chunks.append({"text": current, "line_start": start_line, "line_end": end_line})
        current = paragraph["text"][:max_chars]
        start_line = paragraph["line"]
        end_line = paragraph["line"]
    if current:
        chunks.append({"text": current, "line_start": start_line, "line_end": end_line})
    return chunks


def make_card_id(content_hash: str, card_type: str, index: int, text: str) -> str:
    payload = f"{content_hash}:{card_type}:{index}:{text}".encode("utf-8")
    return hashlib.sha256(payload).hexdigest()[:24]


def make_cards(path: Path, card_type: str, as_of: str, source_kind: str, max_chars: int, tags: list[str]) -> list[dict]:
    text = path.read_text(encoding="utf-8-sig")
    content_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()
    cards = []
    for index, chunk in enumerate(chunk_text(text, max_chars), 1):
        chunk_text_value = chunk["text"]
        cards.append(
            {
                "schema_version": "2026-07-13.1",
                "id": make_card_id(content_hash, card_type, index, chunk_text_value),
                "type": card_type,
                "title": f"{path.stem} chunk {index}",
                "as_of": as_of,
                "source": {
                    "kind": source_kind,
                    "uri": str(path),
                    "accessed_at": date.today().isoformat(),
                    "content_hash": content_hash,
                },
                "extraction": {
                    "extractor": "knowledge_cards.py",
                    "method": "paragraph_chunking",
                    "max_chars": max_chars,
                },
                "citations": [
                    {
                        "chunk": index,
                        "line_start": chunk["line_start"],
                        "line_end": chunk["line_end"],
                    }
                ],
                "confidence": "unknown",
                "tags": tags,
                "text": chunk_text_value,
                "disclaimer": "Extracted local text card for research review; verify important claims against the original source.",
            }
        )
    return cards


def main() -> None:
    parser = argparse.ArgumentParser(description="Convert local text/markdown files into JSONL knowledge cards.")
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--type", default="ClaimCard")
    parser.add_argument("--as-of", default=date.today().isoformat())
    parser.add_argument("--source-kind", default="user_note")
    parser.add_argument("--max-chars", type=int, default=1200)
    parser.add_argument("--tag", action="append", default=[], help="Optional tag; repeat for multiple tags.")
    args = parser.parse_args()

    cards = []
    for path in args.files:
        cards.extend(make_cards(path, args.type, args.as_of, args.source_kind, args.max_chars, args.tag))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8") as handle:
        for card in cards:
            handle.write(json.dumps(card, ensure_ascii=False) + "\n")
    print(json.dumps({"cards": len(cards), "output": str(args.output)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
