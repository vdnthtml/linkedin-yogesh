# Agent Reach Research Interface

Use the installed `agent-reach` skill whenever public internet research, profile lookup, recent-post discovery, or cross-platform signal collection is needed.

## Research order

1. User-provided profile URL and supplied material.
2. LinkedIn profile route when the Agent Reach LinkedIn connector is ready and authorized.
3. Public company site, biography, press, podcast pages, and recent public posts.
4. Agent Reach web, Exa, Reddit, YouTube, or X routes when they add relevant context.
5. Search snippets only as discovery aids; open the source before using a claim when possible.

## Dossier schema

```json
{
  "profile_id": "p001",
  "profile_url": "https://www.linkedin.com/in/example/",
  "researched_at": "2026-08-26T12:00:00Z",
  "facts": [
    {
      "id": "ev-001",
      "type": "recent_post",
      "text": "Plain factual observation",
      "url": "https://source.example/post",
      "observed_at": "2026-08-25",
      "confidence": "high",
      "allowed_use": ["opener", "business_question"]
    }
  ],
  "hypotheses": [
    {
      "text": "Possible business implication",
      "basis_ids": ["ev-001"],
      "confidence": "low",
      "must_phrase_as_question": true
    }
  ]
}
```

Validate dossiers with `validate-dossier` before copy generation.

## Evidence rules

- A public fact may support a factual observation.
- A plausible implication remains a hypothesis and must be phrased as uncertainty or a question.
- Job title, follower count, or generic company news does not prove pain or intent.
- Do not use protected characteristics, family details, health, financial distress, political beliefs, or other sensitive personal information for personalization.
- Do not manufacture mutual interests from weak clues.
- Record conflicting facts; do not silently choose the more convenient one.
- Public search is not permission to bypass platform controls, rate limits, or access restrictions.

## Research sufficiency

`ready` requires at least one recent, relevant, high- or medium-confidence fact plus a plausible link to the campaign problem. Otherwise mark `research_required`, `generic_allowed`, or `nurture_no_send`.

## Honest fallback

When Agent Reach or LinkedIn access is unavailable:

1. report the unavailable route;
2. use user-supplied data and reachable public sources;
3. lower confidence;
4. do not imitate authenticated profile access;
5. place profiles requiring private or blocked context into the research queue.
