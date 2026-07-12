# Product Requirements — Phase 1 MVP

## 1. Mock Data Generator

**Requirement:** Generate ≥1,000 realistic customer-signal records for a
retail/commercial bank, reproducibly (seeded), across five source types.

| Attribute | Values |
|---|---|
| Sources | customer_feedback, support_ticket, survey_response, app_review, feature_request |
| Product areas | payments, mobile_banking, fraud_detection, account_opening, lending, customer_service |
| Segments | retail, small_business, commercial, wealth_management |
| Time range | Trailing 12 months from a fixed anchor date (deterministic) |

**Record fields:** `record_id`, `customer_id`, `customer_segment`, `date`,
`source`, `channel`, `product_area`, `feedback_text`, `sentiment`, plus
source-specific fields: `severity` (tickets), `star_rating` (app reviews),
`nps_score` (surveys).

### Planted ground truth (the evaluation contract)

The generator doesn't emit random noise — it plants **known themes with known
volumes, sentiments, and trends**, and writes them to
`data/ground_truth_themes.json`. This is the yardstick for the Signal Analysis
Engine: a credible engine must recover the planted signal.

Major planted themes include:

| Theme | Product area | Sentiment | Trend | Design intent |
|---|---|---|---|---|
| Payment transparency (transfer completion unknown) | payments | negative | flat, high volume | The dominant pain point — must be theme #1 |
| Biometric login failures after app updates | mobile_banking | negative | **rising** | The "emerging trend" test case |
| False-positive fraud declines while traveling | fraud_detection | negative | rising | Trend + segment skew (retail travelers) |
| KYC document upload failures / unclear status | account_opening | negative | flat | Onboarding funnel pain |
| Loan application status invisibility | lending | negative | flat | Cross-validates the transparency meta-pattern |
| Bot-to-human escalation friction | customer_service | negative | rising | Service-channel pain |
| Instant transfer praise | payments | positive | flat | Engine must not report only negatives |
| Feature asks: spending insights, multi-currency, joint accounts | various | neutral | flat | Feature-request signal distinct from pain |

Plus background noise themes at low volume so detection isn't trivial.

## 2. Signal Analysis Engine

**Requirement:** An AI pipeline that turns raw records into structured themes.

- Input: feedback records (filterable by product area / date range)
- Output per theme: `name`, `customer_problem`, `evidence` (mention count +
  sample record IDs), `sentiment`, `trend`, `opportunity_hypothesis`
- Outputs are JSON, schema-validated before persistence
- Each analysis run is stored with a run ID so results are comparable

**Acceptance:** Running analysis over the full mock dataset recovers the
planted themes above, including flagging the rising ones as emerging.

## 3. Product Opportunity Generator

**Requirement:** Transform a selected theme (with its evidence) into a
structured opportunity:

`statement`, `target_customer`, `problem`, `solutions[]`,
`business_impact`, `risks[]`, `next_steps[]`.

**Acceptance:** Generated opportunities reference the theme's evidence, name a
specific customer segment, and propose ≥2 solution options with distinct
scope/effort profiles.

## 4. Prioritization

**Requirement:** Score opportunities with **both** RICE and WSJF.

- RICE: reach, impact, confidence, effort → `(R × I × C) / E`
- WSJF: business value, time criticality, risk reduction, job size →
  `(BV + TC + RR) / JS`
- AI suggests initial values **with a written rationale per dimension**
- PM can override any value; both AI and PM values are persisted
- Ranked list re-computes from effective (PM-first) values

**Acceptance:** Overriding a score visibly re-ranks the list; the AI's
original suggestion remains inspectable.

## Non-functional requirements

- Runs fully offline with `AI_PROVIDER=mock` — no API key required to demo
- All secrets via environment variables; `.env.example` documents them
- Deterministic data generation (fixed seed + fixed date anchor)
- Type-safe boundaries: Pydantic at API and AI edges, TypeScript in the UI
