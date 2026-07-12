# Roadmap

## Phase 1 — Foundation MVP (this repo)

| Milestone | Deliverable | Status |
|---|---|---|
| **M1 — Foundation & data** | Repo structure, docs, FastAPI scaffold, Postgres schema, mock data generator (1,200+ records) + ground-truth theme file for evaluation | ✅ In progress |
| **M2 — Signal analysis engine** | AI provider abstraction (Anthropic / OpenAI / Mock), versioned prompts, `/api/signals/analyze` producing themes with evidence, sentiment, and trend | ⬜ |
| **M3 — Opportunities & prioritization** | Opportunity generator workflow; RICE **and** WSJF scoring with AI-suggested values and PM overrides; ranked opportunity list | ⬜ |
| **M4 — Frontend** | Next.js dashboard: signal themes view, opportunity cards, interactive RICE/WSJF editor with live re-ranking and framework toggle | ⬜ |
| **M5 — Polish** | Test coverage, demo script, README screenshots, one-command startup | ⬜ |

## Phase 2 — Market intelligence

- External signal ingestion: news, competitor release notes, app-store reviews
- Embedding-based semantic clustering (pgvector; schema already in place)
- Trend detection across time windows with statistical baselines
- Theme evolution tracking between analysis runs
- Async analysis via task queue

## Phase 3 — Strategy workspace

- Auto-drafted opportunity briefs (one-pager export)
- Roadmap view: quarter-level sequencing from prioritization scores
- Integrations: Jira (push opportunities), Slack (digest of emerging themes)
- Auth (SSO/OIDC), multi-tenant, role-based access
- Alembic migrations, observability (structured logging, tracing on AI calls)

## Explicit non-goals for Phase 1

- No live web scraping — internal signals only, from generated mock data
- No auth or multi-tenancy
- No fine-tuning or custom models — prompt-engineering over hosted LLMs
- No real-time streaming ingest — batch import is the Phase 1 contract
