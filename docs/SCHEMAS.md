# Data Contracts

## Campaign JSON

Required fields:

```json
{
  "campaign_id": "agency-founders-q3",
  "name": "Agency founder pipeline",
  "objective": "Start qualified conversations",
  "first_touch_policy": "conversation_first",
  "offer": {
    "outcome": "...",
    "mechanism": "...",
    "proof_inventory": []
  }
}
```

Recommended:

- `platform`
- `icp`
- `exclusions`
- `problem_hypothesis`
- `success_event`
- `approval_owner`
- `volume`
- `window`
- `stop_conditions`

Allowed first-touch policies:

- `conversation_first`
- `direct_offer`

## Profile CSV

Required columns:

```text
profile_id,name,profile_url,role_cluster,problem_cluster
```

Recommended columns:

```text
company,signal_type,icp_fit,trigger_strength,problem_alignment,
proof_relevance,evidence_depth,warmth,disqualified,evidence_json
```

Each score is 0–5. `evidence_json` is a quoted JSON list. Mark explicit bad fits and opt-outs as disqualified.

## Research dossier

```json
{
  "profile_id": "p001",
  "profile_url": "https://www.linkedin.com/in/example/",
  "researched_at": "2026-08-26T12:00:00Z",
  "facts": [
    {
      "id": "ev-001",
      "type": "recent_post",
      "text": "Observed fact",
      "url": "https://source.example/",
      "observed_at": "2026-08-25",
      "confidence": "high",
      "allowed_use": ["opener"]
    }
  ],
  "hypotheses": [
    {
      "text": "Possible interpretation",
      "basis_ids": ["ev-001"],
      "confidence": "medium",
      "must_phrase_as_question": true
    }
  ]
}
```

Facts need IDs, text, URLs, and `high`, `medium`, or `low` confidence.

## Conversation-first angle portfolio

```json
{
  "campaign_id": "campaign-v2",
  "first_touch_policy": "conversation_first",
  "prospects": [
    {
      "profile_id": "p001",
      "name": "Ari Example",
      "recommended_angle_id": "ari-origin-v1",
      "evidence": [
        {
          "id": "ev-001",
          "type": "public_profile",
          "text": "Moved from enterprise operations into ownership",
          "url": "https://source.example/profile"
        }
      ],
      "angles": [
        {
          "angle_id": "ari-origin-v1",
          "family": "origin_story",
          "recommended": true,
          "message": "Ari\n\nenterprise ops to owning a local shop is a wild turn\n\nwhat made you do it?",
          "evidence_ids": ["ev-001"]
        },
        {
          "angle_id": "ari-moment-v1",
          "family": "recent_moment",
          "recommended": false,
          "message": "saw the second location opened\n\ndid that happen faster than planned?",
          "evidence_ids": ["ev-001"]
        },
        {
          "angle_id": "ari-craft-v1",
          "family": "craft_curiosity",
          "recommended": false,
          "message": "you talk about humidity more than most shops\n\ndo customers ask about it first?",
          "evidence_ids": ["ev-001"]
        }
      ],
      "next_if_they_reply": "Respond to what Ari says before asking another question.",
      "commercial_bridge_later": "Only if response coverage arises, ask how new inquiries are handled."
    }
  ]
}
```

Conversation-first validation requires:

- at least three angles;
- at least three distinct families;
- exactly one `recommended: true`;
- a matching `recommended_angle_id`;
- at least one valid `evidence_id` per angle;
- at most one question per first touch;
- no premature commercial-intent patterns.

## Message bundle

Use a message bundle for warm, active, reactivation, lead-magnet, or approved direct-offer sequences:

```json
{
  "profile_id": "p001",
  "motion": "warm_signal",
  "intent_state": "neutral",
  "angle_id": "trigger-led-v1",
  "evidence": [
    {
      "id": "ev-001",
      "type": "recent_post",
      "text": "...",
      "url": "https://source.example/"
    }
  ],
  "messages": [
    {
      "sequence": 1,
      "purpose": "personalization",
      "text": "send-ready text",
      "evidence_ids": ["ev-001"]
    },
    {
      "sequence": 2,
      "purpose": "business_question",
      "text": "one question?",
      "evidence_ids": []
    }
  ]
}
```

Personalization purposes require evidence IDs. `personal_connection` also requires evidence whose type is `personal_connection`.

## Outcome event

```json
{
  "campaign_id": "agency-founders-q3",
  "profile_id": "p001",
  "event": "positive_reply",
  "occurred_at": "2026-08-26T12:30:00Z",
  "segment_id": "agency_founder|pipeline|warm_signal",
  "angle_id": "origin-story-v1",
  "message_version": "m1",
  "prompt_version": "dm-2.0",
  "channel": "linkedin"
}
```

Allowed event names:

```text
sent, accepted, opened, replied, positive_reply, negative_reply,
qualified, call_offered, call_booked, showed, won, lost, opt_out
```

The logger adds `event_id` and `recorded_at` when missing.

## Campaign outputs

`init-campaign` produces:

- `campaign_state.json`
- `profiles_segmented.csv`
- `generation_queue.json`

`report` produces a JSON object containing:

- event count and minimum-sample policy;
- per-segment/angle sent, reply, positive, and call counts;
- reply/positive/call rates;
- Wilson 95% reply interval;
- smoothed positive-reply estimate;
- proposed decision and human-approval requirement.
