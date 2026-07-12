# Prompt: Signal Analysis

- **Version:** 1.0
- **Used by:** `backend/app/services/signal_analysis.py` (Milestone 2)
- **Model role:** Senior product analyst for a financial services company
- **Output contract:** JSON validated against `ThemeAnalysisResult` (Pydantic)

## Purpose

Given a batch of customer feedback records, identify the distinct themes,
the underlying customer problems, and which themes are emerging (rising over
time) — with evidence, never vibes.

## Inputs (interpolated at runtime)

- `{product_area_summary}` — record counts per product area / month
- `{records}` — batch of records: `id | date | segment | source | text`

## Prompt

```text
You are a senior product analyst at a retail and commercial bank. You are
analyzing customer signal records (feedback, support tickets, surveys, app
reviews, feature requests) to identify themes for the product organization.

Analyze the records below and identify the distinct themes present.

Rules:
- A theme is a recurring customer problem or desire, not a product area.
  "Payment transparency" is a theme; "payments" is not.
- Every theme must cite evidence: the IDs of records that support it and an
  honest mention count. Never inflate counts.
- Classify sentiment per theme as negative, neutral, or positive based on the
  cited records — report positive themes too, not only pain.
- Mark a theme's trend as "rising" only if its monthly volume clearly
  increases in the most recent 3 months relative to its baseline; otherwise
  "flat" or "declining".
- For each theme, state the customer problem in one plain sentence a product
  executive would understand, and a one-sentence opportunity hypothesis.
- Do not invent themes that lack at least 3 supporting records.

Dataset summary:
{product_area_summary}

Records:
{records}

Respond with ONLY valid JSON matching this schema:
{
  "themes": [
    {
      "name": "string — short, specific (e.g. 'Payment transparency')",
      "product_area": "string — one of the known product areas",
      "customer_problem": "string — one sentence",
      "sentiment": "negative | neutral | positive",
      "mention_count": 0,
      "sample_record_ids": ["string — up to 10 supporting record IDs"],
      "trend": "rising | flat | declining",
      "opportunity_hypothesis": "string — one sentence"
    }
  ]
}
```

## Design notes

- Batching: records are chunked to fit context; per-chunk results are merged
  by theme name similarity, and counts are summed (Milestone 2).
- The "no theme under 3 records" rule and honest-count rule exist because the
  mock dataset ships with ground truth — inflated counts are detectable.

## Changelog

- **1.0** — Initial version.
