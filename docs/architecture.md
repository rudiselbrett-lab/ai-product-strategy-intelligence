# Architecture

## Overview

Three-tier enterprise architecture with the AI layer treated as a first-class,
provider-agnostic service.

```
┌──────────────────────────────────────────────────────────┐
│  Frontend — Next.js (TypeScript)                         │
│  Dashboard · Signal themes · Opportunities · RICE/WSJF   │
└────────────────────────┬─────────────────────────────────┘
                         │ REST (JSON)
┌────────────────────────▼─────────────────────────────────┐
│  Backend — FastAPI (Python)                              │
│                                                          │
│  api/routes/      thin HTTP routers                      │
│  services/        business logic per domain              │
│  ai/              provider abstraction (see below)       │
│  datagen/         mock enterprise data generator         │
│  models/          SQLAlchemy ORM                         │
│  schemas/         Pydantic request/response contracts    │
│  core/            config (env-driven), constants         │
└────────────────────────┬─────────────────────────────────┘
                         │ SQLAlchemy / psycopg
┌────────────────────────▼─────────────────────────────────┐
│  PostgreSQL 16 + pgvector                                │
│  feedback_records · themes · opportunities ·             │
│  prioritization_scores                                   │
└──────────────────────────────────────────────────────────┘
```

## Key decisions

### 1. Provider-agnostic AI layer

All LLM access goes through a single `AIProvider` interface with three
implementations, selected by the `AI_PROVIDER` environment variable:

- `anthropic` — Claude via the Anthropic API
- `openai` — GPT via the OpenAI API
- `mock` — deterministic, realistic responses with **no API key and no cost**

The mock provider isn't a stub that returns `"ok"` — it produces structured,
plausible analysis derived from the input data, so the entire platform demos
end to end offline. Swapping to a live provider is a one-line env change.

*Why:* vendor portability is a real enterprise requirement, and a portfolio
project that reviewers can run without paying for tokens gets actually run.

### 2. Prompts as versioned artifacts

Prompts live in `/prompts/*.md` and are loaded at runtime, not embedded as
string literals. Each prompt file documents its purpose, inputs, and the JSON
schema it must return. Changing analytical behavior is a reviewable diff.

### 3. Structured outputs, validated

Every AI call requests JSON and validates it against a Pydantic schema before
anything touches the database. Malformed output is rejected and retried, never
stored. The system's contracts are typed end to end:
Pydantic (API + AI boundaries) → SQLAlchemy (persistence) → TypeScript (UI).

### 4. AI suggests, PM overrides — in the data model

`prioritization_scores` stores `ai_values` and `pm_values` separately, and the
effective score is computed from the PM's values where present, falling back
to the AI's. The audit trail of machine suggestion vs. human judgment is a
schema-level guarantee, not a UI convention.

### 5. pgvector from day one, semantic search later

`feedback_records.embedding` (nullable vector column) ships in Phase 1 so the
schema is ready, but Phase 1 theme analysis works on batched text — no
embedding cost required for the MVP. Phase 2 turns on embedding-based
clustering without a migration that rewrites the table.

## Data model

```
feedback_records            themes                      opportunities
─────────────────           ─────────────────           ─────────────────
id (pk)                     id (pk)                     id (pk)
customer_id                 analysis_run_id             theme_id (fk)
customer_segment            name                        statement
date                        product_area                target_customer
source                      customer_problem            problem
channel                     sentiment                   solutions (json)
product_area                mention_count               business_impact
feedback_text               trend                       risks (json)
sentiment                   sample_record_ids (json)    next_steps (json)
severity                    created_at                  status
star_rating                                             created_at
nps_score                                                    │
embedding (vector, null)                                     ▼
created_at                                  prioritization_scores
                                            ─────────────────
                                            id (pk)
                                            opportunity_id (fk)
                                            framework (rice | wsjf)
                                            ai_values (json)
                                            pm_values (json, null)
                                            ai_score
                                            final_score
                                            rationale
                                            updated_at
```

## Analysis pipeline (Phase 1)

```
mock_feedback.csv
   │  POST /api/feedback/import
   ▼
feedback_records ──► Signal Analysis Engine ──► themes (+ evidence links)
                     (batch → LLM → validate)        │
                                                     ▼
                     Opportunity Generator ──► opportunities
                     (theme + evidence → LLM)        │
                                                     ▼
                     Prioritization Service ──► RICE + WSJF scores
                     (AI-suggested, PM-editable)
```

## Configuration & secrets

All configuration is environment-driven via `pydantic-settings`
(`backend/app/core/config.py`). `.env.example` documents every variable.
No secrets in code, ever; `.env` is gitignored.

## Deliberate simplifications (and their upgrade path)

| Simplification | Production path |
|---|---|
| `create_all` on startup | Alembic migrations |
| No auth | SSO/OIDC in Phase 3 |
| Sync analysis endpoint | Task queue (e.g., ARQ/Celery) for long runs |
| Single tenant | Org-scoped rows + row-level security |
