# Campaign Contract and Segmentation

## 1. Define the contract

Do not begin with copy. Capture:

| Field | Required decision |
|---|---|
| Campaign ID | Stable machine-readable identifier |
| Objective | One primary outcome, such as qualified calls |
| Offer | Outcome, mechanism, proof, price context, and delivery constraints |
| ICP | Role, company, industry, geography, maturity, and buying context |
| Exclusions | Bad fit, competitors, existing clients, opt-outs, sensitive categories |
| Problem hypothesis | Pain or desired outcome the offer plausibly addresses |
| Platform | LinkedIn, email, or coordinated sequence |
| First-touch policy | `conversation_first` or explicitly approved `direct_offer` |
| Success event | Positive reply, qualified reply, call booked, show, or win |
| Volume and window | Expected sends and measurement period |
| Approval owner | Person who approves copy and live activation |

## 2. Classify the motion

Choose exactly one primary motion per person:

- `cold_new_connection`: no observed engagement or prior exchange;
- `warm_signal`: like, comment, follow, profile view, connection acceptance, or relevant interaction;
- `lead_magnet`: requested, downloaded, or commented for an asset;
- `reactivation`: prior conversation exists but is dormant;
- `referral_partner`: partnership, referral, or collaborator path;
- `active_reply`: current two-way conversation;
- `nurture_no_send`: insufficient fit, evidence, timing, or consent.

Do not infer buying intent from a job title alone. A signal changes context; it does not prove need.

## 3. Score fit and readiness

Score each factor from 0–5:

| Factor | Points per level | Maximum |
|---|---:|---:|
| ICP fit | 6 | 30 |
| Trigger strength | 4 | 20 |
| Problem alignment | 4 | 20 |
| Proof relevance | 2 | 10 |
| Evidence depth | 2 | 10 |
| Warmth | 2 | 10 |

Bands:

- `P0`: 80–100, review first;
- `P1`: 65–79, normal campaign queue;
- `P2`: 50–64, research or lower-touch test;
- `N0`: below 50 or disqualified, no-send/nurture.

The score prioritizes attention; it is not a claim that someone wants to buy.

## 4. Segment before angle creation

Primary segment key:

`role_cluster | problem_cluster | motion`

Useful secondary dimensions include company maturity, industry, geography, observed trigger, current solution, proof match, and language. Do not create a segment with no meaningful messaging difference.

Generate an angle portfolio, then assign one initial angle to an experiment cell. Candidate families include:

- `trigger_led`: recent, relevant business change;
- `origin_story`: career turn, founding, ownership, or entry into the market;
- `specific_choice`: distinctive hiring, positioning, operating, service, or growth decision;
- `recent_moment`: post, hire, expansion, project, customer story, or milestone;
- `craft_curiosity`: an easy question about work the person clearly knows;
- `identity_or_legacy`: public family, veteran, community, or tenure context;
- `playful_detail`: an unusual but safe detail that invites a human answer;
- `problem_led`: visible problem or stated priority, generally reserved for warm context or approved direct-offer motion;
- `proof_led`: close proof analogue exists;
- `relationship_led`: legitimate warm context;
- `asset_intent`: asset request reveals a topic of interest;
- `context_reactivation`: prior conversation provides the frame;
- `mutual_value`: referral or partner benefit;
- `hypothesis_led`: honest, low-certainty question with no invented premise.

For cold `conversation_first` profiles, create at least three candidates from different families. Select one primary angle for each test cell, but preserve the alternatives for human review. The first-touch angle is scored for reply-worthiness; offer proximity is a later routing factor.

## 5. Batch input schema

Required CSV fields:

`profile_id,name,profile_url,role_cluster,problem_cluster`

Recommended fields:

`company,signal_type,icp_fit,trigger_strength,problem_alignment,proof_relevance,evidence_depth,warmth,disqualified,evidence_json`

Each score is 0–5. `evidence_json` is a JSON list of source objects. Keep secrets and private data out of this file.

## 6. Experimental design

- Hold segment, offer, and motion stable within a comparison.
- Change one material feature at a time: opener angle, asset, follow-up timing, micro-burst vs combined format, or call ask.
- Use stable `segment_id`, `angle_id`, `message_version`, and `prompt_version` values.
- Predefine the decision event and minimum sample. Default: at least 20 sends per cell before directional action; use more for business-critical decisions.
- Review negative replies and opt-outs qualitatively even when the sample is small.

## 7. Approval brief

Before sending, show:

- audience and exclusions;
- segment counts and priority bands;
- exact message variants;
- evidence and known uncertainty;
- volume, timing, and channel;
- stop conditions;
- measurement plan;
- approval owner and version.
