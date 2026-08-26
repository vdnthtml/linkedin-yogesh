# Cofounder Handoff

## What this is

LinkedIn Yogesh is a campaign and conversation intelligence layer. It is not one prompt that writes generic DMs and it is not a LinkedIn sending bot.

Give it one profile or fifty. It first establishes the campaign truth, classifies the relationship/motion, checks fit, researches public evidence, segments the list, and creates several genuinely different conversational entries. Only then does it recommend a first touch.

The system keeps the eventual commercial route visible to the operator but outside a cold conversation-first opener.

## The three coordinated skills

1. **Outreach Campaign Architect** owns the campaign contract, motion, scoring, segmentation, research queue, angle portfolio, experiment cells, approvals, and outcome loop.
2. **Hyper-Specific DM** turns verified signals into distinct conversational doors, recommends the best entry, follows real replies, and introduces a commercial bridge only when relevance appears.
3. **LinkedIn Content Magnet** creates the trust shelf, narrative content, lead-magnet hand raise, and comment-to-DM path that make conversations warmer.

The standard-library Python engine supplies deterministic controls underneath the skills.

## The V1 mistake and V2 correction

The first approach was factually personalized but still felt like AI. Every profile received a version of:

```text
noticed a researched fact → asked an offer-adjacent operational question
```

The facts changed. The sales skeleton did not.

V2 corrects that failure:

- cold first touches default to `conversation_first`;
- each prospect requires at least three different angle families;
- the primary angle is selected for conversational pull, not closeness to the offer;
- one exact observation and one low-work question are usually enough;
- product, proof, ROI, automation, pain diagnosis, calendar, and call language are blocked;
- the reply path follows what the person says before the funnel;
- commercial routing is stored separately and used only when relevant.

## What happens with 50 profiles

1. Confirm offer, proof, ICP, exclusions, success event, and approval owner.
2. Choose `conversation_first` or an explicitly approved `direct_offer` policy.
3. Normalize the profile batch and classify each motion.
4. Score fit/readiness and assign P0, P1, P2, or N0.
5. Segment by role, problem, and motion.
6. Research eligible profiles and build inspectable evidence ledgers.
7. Generate three or more distinct angles per cold prospect.
8. Recommend one opener and keep reply/commercial routing separate.
9. Run deterministic validation and human review.
10. Execute only through a separately approved platform workflow.
11. Append outcomes and compare stable experiment cells after enough sample.
12. Approve or reject the proposed next version.

## Fixed controls versus learnable variables

| Fixed | Learnable |
|---|---|
| factual provenance | angle family by segment |
| no sensitive targeting | micro-burst vs combined message |
| no fabricated personal connection | specificity and question shape |
| opt-out suppression | post-reply asset/proof selection |
| human approval before send | follow-up timing |
| append-only outcome history | qualification/call phrasing |
| no silent prompt mutation | coordinated channel sequence |

## Definition of good

A strong first touch is:

- truthful and non-invasive;
- based on one exact, inspectable detail;
- meaningfully different from the other candidate angles;
- easy to answer from lived memory;
- consistent with the sender's real voice;
- free of premature commercial intent when conversation-first;
- capable of producing useful context even if no sale occurs.

The system cannot guarantee every person replies. “Always a hit” means the outreach is always relevant, truthful, reviewable, and capable of improving the next version—not a promise of 100% conversion.

## How the learning loop works

Outcomes are stored as immutable events. The report groups stable segments and angles, shows sample size and uncertainty, and proposes one of four actions:

- hold for sample;
- scale candidate;
- iterate candidate;
- retire candidate.

No metric automatically rewrites a prompt or changes a live campaign.

## Current authority boundary

The repository prepares research, segmentation, messages, content, review packets, and learning proposals. It does not send DMs, emails, requests, comments, or calendar invites. Execution needs an explicitly approved account, batch, copy version, platform workflow, limits, stop rules, and owner.

## Start here

- Technical design: [ARCHITECTURE.md](ARCHITECTURE.md)
- Operator walkthrough: [QUICKSTART.md](QUICKSTART.md)
- Daily SOP: [OPERATING_MANUAL.md](OPERATING_MANUAL.md)
- Data contracts: [SCHEMAS.md](SCHEMAS.md)
- Machine-readable inventory: [`../manifest.json`](../manifest.json)
