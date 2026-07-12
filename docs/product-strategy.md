# Product Strategy — AI Product Strategy Intelligence Platform

## Vision

Product managers at enterprise companies are drowning in customer signal —
support tickets, app reviews, surveys, sales notes — and starving for insight.
Today, turning that raw signal into a prioritized roadmap is manual, slow, and
biased toward the loudest recent voice.

**This platform is a product intelligence system, not a chatbot.** It ingests
customer signals, uses AI to surface themes and pain points with evidence,
transforms them into structured product opportunities, and scores them with PM
prioritization frameworks — while keeping the product manager in control of
every judgment call.

## The problem

| Today | Consequence |
|---|---|
| Feedback lives in 5+ disconnected systems | No single view of what customers are saying |
| Theme discovery is manual (spreadsheets, sticky notes) | Weeks of analyst time per quarterly review |
| Prioritization is opinion-driven | HiPPO decisions; weak evidence trail for leadership |
| Emerging problems surface late | Issues become churn drivers before they become roadmap items |

## Who it's for

- **Primary:** Product managers and group PMs at enterprise companies
  (the reference implementation models a retail/commercial bank).
- **Secondary:** Product leaders who need an evidence-backed view of the
  opportunity landscape for planning and investment decisions.

## Product principles

1. **Evidence over opinion.** Every theme and opportunity links back to the
   actual customer records that support it. Counts, trends, and quotes are
   first-class.
2. **AI recommends, the PM decides.** The system suggests themes, opportunity
   framings, and prioritization scores — and records both the AI suggestion
   and the PM's override. Human judgment is a feature, not a workaround.
3. **Pipeline, not conversation.** Analysis is a structured, repeatable
   workflow with validated outputs, so results are comparable across runs and
   defensible in a roadmap review.
4. **Prompts are product assets.** Analysis prompts are versioned artifacts
   (`/prompts`), reviewed like code, because they encode the product's
   analytical judgment.

## Differentiation

Generic "chat with your data" tools answer questions you already know to ask.
This platform is opinionated about the PM workflow itself:
signal → theme → opportunity → prioritized recommendation — with
prioritization frameworks (RICE and WSJF) built in, not bolted on.

## Success measures (Phase 1)

- A PM can go from raw feedback to a prioritized opportunity list in one
  session, end to end.
- Theme detection recovers the known signal planted in the mock dataset
  (the dataset ships with ground truth for exactly this evaluation —
  see `docs/product-requirements.md`).
- Every opportunity shows its evidence trail and both AI-suggested and
  PM-adjusted scores.

## Phase overview

- **Phase 1 (this repo):** Internal signals (mock financial-services data),
  AI theme analysis, opportunity generation, RICE + WSJF prioritization,
  dashboard UI.
- **Phase 2:** External market signals (news, competitor releases, app-store
  scraping), embedding-based semantic clustering via pgvector, trend
  forecasting.
- **Phase 3:** Strategy outputs (auto-drafted opportunity briefs, roadmap
  views), integrations (Jira, Slack), multi-tenant + auth.

See `docs/roadmap.md` for the milestone-level plan.
