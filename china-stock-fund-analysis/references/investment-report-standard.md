# Investment Report Publication Standard

Use this reference whenever the deliverable is a formal investment report or PDF.

## Required Section Order

1. Cover: report title, subtitle, scope, data cut-off, publication date, author label, confidentiality label.
2. Executive dashboard: market regime, confidence, risk bias, three key conclusions, and key indicators.
3. Evidence and key drivers: each claim includes evidence, causal chain, implication, and invalidation signal.
4. Capital-flow map: global, Stock Connect, A-share, and ETF flows; label estimates and unavailable fields.
5. Scenario matrix: bullish/base/bearish probability range, triggers, implications, and invalidation conditions.
6. Risk dashboard: severity, horizon, observable signal, and response for review.
7. Detailed analysis: only sections supported by the available evidence.
8. Sources, methodology, limitations, and disclaimer.

## Editorial Rules

- Lead with the conclusion; place method and source detail later.
- Use no more than three message colors: navy for structure, blue for neutral information, red/amber only for risk.
- Use tables for comparison, not for long prose. Keep cells concise.
- Put units and dates in column headers. Use consistent decimal precision.
- Cite a source identifier near every decision-relevant number; list full URLs in the appendix.
- Explicitly label facts, calculations, interpretations, and scenarios.
- Do not use decorative stock photos, gradients, fake ratings, or unsupported target prices.
- Include page numbers, report date, and `Research material - not investment advice` in the footer.

## JSON Input Contract

The bundled renderer accepts UTF-8 JSON. Minimal example:

```json
{
  "title": "A-share Daily Investment Brief",
  "subtitle": "Cross-asset signals, capital flows and scenarios",
  "as_of": "2026-07-11 15:00 CST",
  "author": "Research Assistant",
  "confidentiality": "For research discussion only",
  "regime": {"label": "Neutral", "confidence": "Medium", "risk_bias": "Balanced"},
  "key_conclusions": ["Conclusion one", "Conclusion two", "Conclusion three"],
  "indicators": [{"name": "SSE Composite", "value": "3,500", "change": "+0.6%", "signal": "Neutral"}],
  "drivers": [{"title": "Rates and growth", "tag": "Interpretation", "evidence": "...", "chain": "...", "implication": "...", "invalidation": "..."}],
  "flows": [{"channel": "ETF", "direction": "Inflow", "magnitude": "CNY 1.2bn", "quality": "Estimate", "interpretation": "..."}],
  "scenarios": [{"name": "Base", "probability": "50%-60%", "triggers": "...", "implications": "...", "invalidation": "..."}],
  "risks": [{"risk": "Liquidity reversal", "severity": "High", "horizon": "1-4 weeks", "signal": "...", "response": "Review exposure"}],
  "sections": [{"title": "A-share structure", "paragraphs": ["..."], "bullets": ["..."]}],
  "sources": [{"id": "S1", "name": "Source name", "url": "https://example.com", "accessed": "2026-07-11"}],
  "methodology": ["Method note"],
  "limitations": ["Limitation note"]
}
```

Use plain strings for all displayed fields. Missing optional arrays may be omitted. The renderer must not invent missing analysis.

## Pre-delivery Gate

- Confirm the PDF opens and has at least one page.
- Extract text and confirm title, cut-off date, disclaimer, and source appendix are present.
- Render every page to PNG and inspect typography, Chinese glyphs, page breaks, tables, footer, and white space.
- Confirm all URLs are readable in the appendix and no placeholder or tool token remains.
- Deliver the PDF only after all checks pass.
