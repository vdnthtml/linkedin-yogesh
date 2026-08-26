# Architecture

## 1. System objective

LinkedIn Yogesh converts a profile batch and a campaign thesis into reviewable conversation decisions. It is designed around one constraint: a language model may propose research, segmentation, copy, and learning, but it cannot turn inference into truth or a draft into permission.

The system combines:

- flexible model judgment for research synthesis, angle ideation, writing, and reply interpretation;
- deterministic code for scoring, routing, schema validation, copy gates, append-only events, and uncertainty reporting;
- explicit human approval at every external-effect boundary.

## 2. Layers

```text
┌──────────────────────────────────────────────────────────────────┐
│ Operator layer                                                   │
│ Offer, ICP, exclusions, sender voice, proof, approval, execution │
└───────────────────────────────┬──────────────────────────────────┘
                                │
┌───────────────────────────────▼──────────────────────────────────┐
│ Campaign intelligence layer                                     │
│ Contract → motion → score → segment → queue → experiment cell   │
└───────────────────────────────┬──────────────────────────────────┘
                                │
┌───────────────────────────────▼──────────────────────────────────┐
│ Research and evidence layer                                     │
│ Public signals → fact ledger → confidence → allowed use         │
└───────────────────────────────┬──────────────────────────────────┘
                                │
┌───────────────────────────────▼──────────────────────────────────┐
│ Conversation layer                                              │
│ 3+ angles → selection → first touch → reply route → bridge       │
└───────────────────────────────┬──────────────────────────────────┘
                                │
┌───────────────────────────────▼──────────────────────────────────┐
│ Deterministic control layer                                     │
│ Evidence QA, diversity gate, sales-latency gate, opt-outs        │
└───────────────────────────────┬──────────────────────────────────┘
                                │ explicit approval
┌───────────────────────────────▼──────────────────────────────────┐
│ External execution layer (not bundled)                          │
│ LinkedIn, email, CRM, calendar, automation                       │
└───────────────────────────────┬──────────────────────────────────┘
                                │
┌───────────────────────────────▼──────────────────────────────────┐
│ Learning layer                                                  │
│ Immutable events → metrics + uncertainty → proposed next version │
└──────────────────────────────────────────────────────────────────┘
```

## 3. Campaign state flow

### 3.1 Contract

Every campaign starts with a stable contract:

- objective and success event;
- offer, mechanism, proof inventory, and delivery constraints;
- ICP and exclusions;
- platform and volume;
- first-touch policy;
- approval owner and stop conditions.

The contract prevents copy generation from inventing the business strategy.

### 3.2 Motion classification

Each profile receives one primary motion:

- `cold_new_connection`
- `warm_signal`
- `lead_magnet`
- `reactivation`
- `referral_partner`
- `active_reply`
- `nurture_no_send`

A title is not buying intent. A like or comment changes context but does not prove need.

### 3.3 Score and segment

Profiles are scored from six 0–5 inputs:

| Factor | Maximum |
|---|---:|
| ICP fit | 30 |
| Trigger strength | 20 |
| Problem alignment | 20 |
| Proof relevance | 10 |
| Evidence depth | 10 |
| Warmth | 10 |

Priority bands:

- `P0`: 80–100
- `P1`: 65–79
- `P2`: 50–64
- `N0`: below 50 or disqualified

The score prioritizes attention. It never claims that someone wants to buy.

Primary segmentation key:

```text
role_cluster | problem_cluster | motion
```

Secondary fields—company maturity, observed trigger, geography, proof match, and current solution—are used only when they create a meaningful messaging difference.

## 4. Evidence model

Each personalized claim should map to a fact with:

```text
id
type
text
url
observed_at
confidence
allowed_use
```

Facts and hypotheses remain separate. A hypothesis stores its basis IDs and must be phrased as uncertainty.

Evidence rules:

- public does not automatically mean appropriate;
- current, business-relevant, inspectable sources outrank stale snippets;
- a personal connection needs personal-connection evidence;
- conflicting sources route the profile to research or hold;
- public-web research cannot be described as authenticated LinkedIn scraping.

## 5. Conversation architecture

### 5.1 Why an angle portfolio exists

The failed first version of the system selected one fact and forced it into a question near the offer. The facts differed, but the conversational skeleton did not.

V2 requires at least three candidates from different families:

- `origin_story`
- `specific_choice`
- `recent_moment`
- `craft_curiosity`
- `identity_or_legacy`
- `playful_detail`
- `warm_context`

Two drafts do not count as different angles when they use the same evidence and ask the same underlying question.

### 5.2 `conversation_first`

The first-touch objective is a genuine reply.

Typical form:

```text
presence ping

one exact observation

one low-work curiosity question
```

The deterministic validator requires an evidence ledger, at least one valid evidence ID per angle, three angle families, and exactly one recommended candidate. It rejects unresolved placeholders, multiple questions, missing evidence, and premature product, proof, ROI, automation, diagnosis, calendar, or call language.

### 5.3 `direct_offer`

Direct-offer outreach is a separate policy. It requires explicit campaign approval and enough offer strength, proof, relevance, and risk reversal to justify immediate commercial clarity. It cannot masquerade as social conversation.

### 5.4 Reply routing

Replies are classified as curious, problem-aware, solution-aware, high intent, neutral, skeptical, not now, not fit, or opt-out.

The response order is:

1. answer the prospect's direct question;
2. respond to the material content of what they said;
3. mirror length and energy without mimicking slang;
4. stay with substantive context before steering;
5. ask one next question only when it helps;
6. offer proof, an asset, or a call when it answers the present need.

The commercial route may be planned. The recipient should not feel the dialogue was predetermined.

## 6. Content and lead-magnet architecture

The Content Magnet skill provides the warm-demand layer:

```text
real operator insight
      ↓
narrative, human-written content
      ↓
valuable lead magnet aligned to the ICP
      ↓
single-keyword hand raise
      ↓
asset delivery + qualifying conversation
      ↓
call only when fit and interest exist
```

Content and outbound share evidence, sender voice, audience, and outcome tracking, but they remain separate experiment cells.

## 7. Deterministic engine

The standard-library Python CLI exposes five commands:

| Command | Function |
|---|---|
| `init-campaign` | Validate the campaign, score profiles, assign motion/segment/priority, and create queues |
| `validate-dossier` | Require source URLs and confidence for research facts |
| `validate-messages` | Validate evidence-backed sequences or conversation-first angle portfolios |
| `log-outcome` | Append a normalized event to JSONL without rewriting history |
| `report` | Group outcomes by segment/angle and produce uncertainty-aware recommendations |

The report uses a Wilson interval for reply rate and a smoothed Beta mean for positive replies. A minimum sample gate prevents tiny cells from declaring victory.

## 8. Learning architecture

```text
sent → replied → positive/negative → qualified → call → show → win/loss
```

Events are append-only. Reports may propose:

- hold for more sample;
- scale candidate;
- iterate candidate;
- retire candidate.

They cannot modify a live prompt, message, segment, or sending workflow. A human approves a new version with stable `segment_id`, `angle_id`, `message_version`, and `prompt_version` values.

## 9. Trust and authority boundaries

### Model may propose

- fact synthesis and confidence;
- segmentation notes;
- angle candidates;
- copy and reply routes;
- content and lead magnets;
- test and learning recommendations.

### Deterministic controls decide

- required fields and schemas;
- score math and priority bands;
- evidence-ID existence;
- angle-family diversity;
- blocked first-touch language;
- opt-out events;
- sample thresholds and metrics.

### Human decides

- campaign truth and offer;
- whether evidence is appropriate;
- final copy and batch scope;
- external sending/automation;
- whether to accept a learning recommendation.

## 10. Repository boundaries

Included:

- reusable skills and reference doctrine;
- deterministic engine;
- synthetic examples and failure fixtures;
- tests, documentation, provenance hashes, and CI.

Excluded:

- raw screenshots and copyrighted playbook exports;
- private prospect lists and generated client sheets;
- cookies, credentials, browser profiles, and connector state;
- live sender integrations and platform automation;
- claims of validated commercial performance.

## 11. Extension points

Safe additions include:

- new public research adapters that emit the dossier contract;
- new channel adapters that preserve evidence and approval rules;
- CRM exporters that operate only after approval;
- additional deterministic quality gates;
- versioned experiment fields and outcome events;
- operator review UIs over the same contracts.

Every external-effect adapter should add an explicit approval boundary, idempotency key, stop conditions, and an execution receipt.
