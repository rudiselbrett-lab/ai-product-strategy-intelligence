# AI Product Strategy Intelligence Platform

An AI-powered product intelligence system that helps product managers turn raw
customer signal into prioritized product strategy — themes with evidence,
structured opportunities, and RICE/WSJF scoring where **AI recommends and the
PM decides**.

> Not a chatbot. A pipeline: **signal → theme → opportunity → prioritized
> recommendation**, with an evidence trail at every step.

The reference implementation models a retail/commercial bank: payments, mobile
banking, fraud detection, account opening, lending, and customer service.

## What it does

1. **Mock enterprise data generator** — 1,200+ seeded, realistic customer
   records (feedback, tickets, surveys, app reviews, feature requests) with
   *planted ground-truth themes*, so the AI pipeline's accuracy is measurable,
   not anecdotal.
2. **Signal Analysis Engine** — batches records through an LLM with versioned
   prompts, producing schema-validated themes: customer problem, evidence
   (counts + record IDs), sentiment, and trend (including emerging-trend
   detection).
3. **Opportunity Generator** — transforms a theme into a structured brief:
   statement, target customer, problem, solution options, business impact,
   risks, next steps.
4. **Prioritization** — RICE **and** WSJF. The AI suggests values with a
   written rationale per dimension; the PM overrides anything; both are
   persisted and the ranked list recomputes from the PM-effective values.

## Architecture

- **Frontend:** Next.js + TypeScript (Milestone 4)
- **Backend:** Python / FastAPI, layered (routes → services → models)
- **Database:** PostgreSQL 16 + pgvector
- **AI:** Provider-agnostic abstraction — `anthropic`, `openai`, or `mock`
  selected by env var. The mock provider runs the full pipeline
  deterministically with **no API key and no cost**.

Details and design decisions: [`docs/architecture.md`](docs/architecture.md)

## Repository layout

```
docs/           product strategy, architecture, roadmap, PRD
prompts/        versioned prompt artifacts (loaded at runtime)
backend/        FastAPI app: api / services / ai / models / datagen
frontend/       Next.js dashboard (Milestone 4)
data/           mock_feedback.csv + ground_truth_themes.json
tests/          pytest suite
```

## Quick start

```bash
# 1. Database (PostgreSQL 16 + pgvector)
docker compose up -d db

# 2. Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example ../.env          # defaults work out of the box
uvicorn app.main:app --reload       # http://localhost:8000/docs

# 3. Load the mock dataset
curl -X POST http://localhost:8000/api/feedback/import
```

Regenerate the dataset (deterministic — same seed, same output):

```bash
cd backend && python scripts/generate_mock_data.py
```

Run tests:

```bash
pip install -r backend/requirements.txt && pytest tests/ -v
```

## Configuration

Everything is environment-driven — see [`.env.example`](.env.example).
No secrets in code. `AI_PROVIDER=mock` (default) needs no key; set
`anthropic` or `openai` plus the matching API key to go live.

## Project status

Phase 1 in progress — see [`docs/roadmap.md`](docs/roadmap.md).

| Milestone | Status |
|---|---|
| M1 — Foundation, schema, mock data generator | ✅ |
| M2 — Signal Analysis Engine | ⬜ |
| M3 — Opportunities + RICE/WSJF | ⬜ |
| M4 — Next.js dashboard | ⬜ |
| M5 — Polish & demo | ⬜ |
