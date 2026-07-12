# Prompt: Prioritization Scoring

- **Version:** 1.0
- **Used by:** `backend/app/services/prioritization.py` (Milestone 3)
- **Model role:** Product operations analyst applying RICE and WSJF
- **Output contract:** JSON validated against `PrioritizationSuggestion` (Pydantic)

## Purpose

Suggest initial RICE and WSJF values for an opportunity, **with a rationale
per dimension**, so a product manager can review, adjust, and own the final
score. The AI's values are suggestions — the PM's overrides always win.

## Inputs (interpolated at runtime)

- `{opportunity}` — the full opportunity brief
- `{theme_evidence}` — mention count, sentiment, trend, segment distribution
- `{dataset_context}` — total records analyzed (so reach is proportionate)

## Prompt

```text
You are a product operations analyst at a retail and commercial bank. Suggest
prioritization scores for the opportunity below using BOTH frameworks.

RICE (score = (reach × impact × confidence) / effort):
- reach: customers affected per quarter, derived from evidence volume and
  segment sizes. An integer estimate.
- impact: 0.25 minimal / 0.5 low / 1 medium / 2 high / 3 massive
- confidence: 0.5 low / 0.8 medium / 1.0 high — driven by evidence strength
- effort: person-months, integer ≥ 1

WSJF (score = (business_value + time_criticality + risk_reduction) / job_size):
- Each dimension uses the modified-Fibonacci scale: 1, 2, 3, 5, 8, 13, 20
- time_criticality: weight rising trends higher — a rising pain point decays
  value faster than a flat one
- risk_reduction: include regulatory and trust exposure (this is a bank)

Rules:
- Justify every value in one sentence citing the evidence or brief.
- Confidence must reflect actual evidence volume: high mention counts and a
  clear trend justify 0.8–1.0; thin evidence caps confidence at 0.5.
- Do not compute the final scores; the system computes them.

Opportunity:
{opportunity}

Evidence context:
{theme_evidence}

Dataset context:
{dataset_context}

Respond with ONLY valid JSON matching this schema:
{
  "rice": {
    "reach": 0, "impact": 0, "confidence": 0, "effort": 0,
    "rationale": {"reach": "…", "impact": "…", "confidence": "…", "effort": "…"}
  },
  "wsjf": {
    "business_value": 0, "time_criticality": 0, "risk_reduction": 0, "job_size": 0,
    "rationale": {"business_value": "…", "time_criticality": "…",
                  "risk_reduction": "…", "job_size": "…"}
  }
}
```

## Design notes

- Scores are computed server-side from stored values — never trusted from the
  LLM — so PM overrides and AI suggestions are always comparable.
- `ai_values` and `pm_values` persist separately (`prioritization_scores`);
  the effective score uses PM values where present, AI values otherwise.

## Changelog

- **1.0** — Initial version.
