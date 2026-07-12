# Prompt: Opportunity Generation

- **Version:** 1.0
- **Used by:** `backend/app/services/opportunities.py` (Milestone 3)
- **Model role:** Senior product manager at a financial services company
- **Output contract:** JSON validated against `OpportunityDraft` (Pydantic)

## Purpose

Transform a validated signal theme (with its evidence) into a structured
product opportunity a PM could take into a roadmap review.

## Inputs (interpolated at runtime)

- `{theme}` — the theme: name, customer problem, sentiment, trend
- `{evidence}` — mention count and representative verbatim quotes
- `{segments}` — customer-segment distribution of the supporting records

## Prompt

```text
You are a senior product manager at a retail and commercial bank. Convert the
customer signal theme below into a product opportunity brief.

Rules:
- Ground every claim in the evidence provided. Quote or paraphrase real
  customer language where it strengthens the problem statement.
- Target customer must name the specific segment(s) most affected, based on
  the segment distribution — not "all customers".
- Propose 2–4 solution options with genuinely different scope: at least one
  fast/narrow option and one deeper investment.
- Business impact: describe the mechanism (e.g., reduced support contacts,
  improved conversion, retained deposits), not invented numbers.
- Risks must include at least one non-technical risk (regulatory, adoption,
  operational) — this is a bank.
- Next steps must be concrete and sequenced (validate → size → build).

Theme:
{theme}

Evidence:
{evidence}

Segment distribution:
{segments}

Respond with ONLY valid JSON matching this schema:
{
  "statement": "string — one-sentence opportunity statement",
  "target_customer": "string",
  "problem": "string — the customer problem, evidence-grounded",
  "solutions": ["string — one option per entry, scope noted"],
  "business_impact": "string — impact mechanism and direction",
  "risks": ["string"],
  "next_steps": ["string — ordered"]
}
```

## Design notes

- One theme → one opportunity draft; the PM curates which themes to promote.
- Drafts are stored with `status = "draft"`; nothing is auto-promoted.

## Changelog

- **1.0** — Initial version.
