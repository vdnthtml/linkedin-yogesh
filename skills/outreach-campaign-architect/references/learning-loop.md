# Controlled Learning Loop

## Event ledger

Outcomes are append-only. Supported events:

`sent, accepted, opened, replied, positive_reply, negative_reply, qualified, call_offered, call_booked, showed, won, lost, opt_out`

Each event needs:

- `event_id`, `campaign_id`, `profile_id`, and `occurred_at`;
- `segment_id`, `angle_id`, `message_version`, and `prompt_version` where applicable;
- channel and optional qualitative reason;
- no secrets or unnecessary message content.

Never overwrite an event to make results look cleaner. Add a correction event or documented audit note.

## Measurement hierarchy

1. wins and qualified opportunities;
2. shows and booked calls;
3. qualified/positive replies;
4. replies and acceptance;
5. reach, impressions, comments, or opens.

Optimize for the highest observable event without ignoring downstream quality.

## Decision cycle

1. Aggregate by segment and angle.
2. Deduplicate profiles per event.
3. Report sample size, raw rate, and uncertainty interval.
4. Read negative replies, objections, and opt-outs qualitatively.
5. Label each cell `hold_for_sample`, `scale_candidate`, `iterate_candidate`, or `retire_candidate`.
6. Write a proposed change with hypothesis, expected effect, risk, and rollback.
7. Require human approval.
8. Create a new immutable version and run it on a fresh cell.

Default directional thresholds in the bundled reporter:

- fewer than 20 sends: hold;
- reply rate at least 25% and positive reply rate at least 12%: scale candidate;
- reply rate below 8%: retire candidate;
- otherwise: iterate candidate.

These are starting policies, not universal truths. Change them in the campaign contract when economics or motion differ.

## What may learn

- segment-specific opener angle;
- micro-burst versus combined delivery;
- specificity and ambiguity level;
- asset selection;
- follow-up interval;
- qualification question;
- call-ask phrasing;
- channel sequence.

## What must remain fixed

- evidence and truthfulness requirements;
- opt-out suppression;
- no sensitive targeting;
- human approval before live effects;
- append-only history;
- one-question discipline;
- no silent prompt mutation.
