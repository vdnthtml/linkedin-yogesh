# Operating Manual

## A. Establish the campaign contract

Before researching or drafting, define:

- objective and success event;
- offer, mechanism, proof inventory, and delivery constraints;
- ICP and exclusions;
- platform and volume;
- first-touch policy;
- approval owner and stop conditions.

Copy `examples/campaign.json`. Leave unsupported proof empty.

### Choose the first-touch policy

Use `conversation_first` for cold profiles when trust is low. Its first goal is a real reply.

Use `direct_offer` only when explicitly approved and supported by enough offer strength, proof, fit, and risk reversal. Never disguise a direct offer as casual curiosity.

Warm signals, lead-magnet requests, referrals, reactivations, and active replies use their true context.

## B. Prepare and segment the batch

Use `examples/profiles.csv` as the column contract. Scores are 0–5. An empty evidence list is valid and routes the profile to research.

```bash
outreach-os init-campaign \
  --spec campaign.json \
  --profiles profiles.csv \
  --out campaign-runs/my-campaign
```

Review:

- `campaign_state.json` for contract and control counts;
- `profiles_segmented.csv` for score, priority, motion, and segment;
- `generation_queue.json` for eligible profiles.

N0 profiles do not receive forced personalization.

## C. Research and build the evidence ledger

Use authorized public sources or a configured research adapter. Prefer current, inspectable sources. Normalize findings to the dossier contract.

```bash
outreach-os validate-dossier --input research_dossiers.json
```

Research is usable only when facts include a source URL and confidence. Keep hypotheses labeled. If sources conflict, hold the profile instead of choosing the convenient version.

Agent Reach can be used as an external research layer when installed. Public search is not authenticated LinkedIn scraping and must never be described as such.

## D. Create the angle portfolio

For each cold conversation-first prospect, create at least three candidates from different families:

- origin story;
- specific choice;
- recent moment;
- craft curiosity;
- identity or legacy;
- playful detail;
- genuine warm context.

Two candidates are not different if they use the same evidence and ask the same underlying question.

Select the angle most likely to earn a natural response. Store these separately:

- `message_now`;
- `next_if_they_reply`;
- `commercial_bridge_later`.

Do not force the commercial bridge into the first touch.

## E. Validate and review copy

```bash
outreach-os validate-messages \
  --input conversation_first_portfolios.json
```

Resolve every error. Review warnings rather than deleting them blindly.

Human review checks:

- evidence accuracy and appropriateness;
- genuine angle diversity;
- one low-work question at most;
- no product/proof/ROI/diagnosis/call language for conversation-first;
- no fake personal connection, admiration, or sender voice;
- no unresolved placeholders;
- no claim that public search is private platform access.

## F. Run real conversations

For every reply:

1. answer the direct question;
2. respond to the material content of the answer;
3. mirror length and energy;
4. stay on a substantive story/opinion for at least one exchange;
5. ask one next question if useful;
6. introduce an asset, proof, or call only when it addresses the present context;
7. suppress opt-outs immediately.

Do not pre-send a branching sequence as though the prospect's response is already known.

## G. Use content and lead magnets

The Content Magnet skill builds the warm layer. Before publishing, confirm:

- every lived detail is supplied by the author;
- the asset is genuinely valuable and aligned to the ICP;
- the CTA and qualifying question are ready;
- someone owns delivery and replies;
- requests, qualified conversations, calls, shows, and wins will be tracked.

The giveaway post earns a hand raise. The DM must still respond like a human rather than immediately reciting discovery.

## H. Log outcomes

Create one JSON event and append it:

```bash
outreach-os log-outcome \
  --ledger campaign-runs/my-campaign/outcomes.jsonl \
  --event-file outcome.json
```

Use stable segment, angle, message, and prompt version IDs. Never rewrite past events to improve reported performance.

## I. Produce learning recommendations

```bash
outreach-os report \
  --ledger campaign-runs/my-campaign/outcomes.jsonl \
  --min-sends 20 \
  --out campaign-runs/my-campaign/learning_report.json
```

The report is a proposal. Read replies qualitatively, inspect sample size, and approve a versioned change. Never overwrite the old prompt, result ledger, or campaign cell.

## J. Stop conditions

Pause a cell or profile when:

- the premise proves wrong;
- negative replies reveal a targeting mismatch;
- an opt-out occurs;
- sources conflict or cannot support the copy;
- platform limits/account safety are unclear;
- the offer changes materially;
- the approval owner has not approved the exact batch and version.

## K. Release checklist

Before any external activation:

- [ ] Contract is current.
- [ ] Profiles are correctly segmented.
- [ ] Evidence links resolve and remain appropriate.
- [ ] Cold profiles have three real angle families.
- [ ] Copy passes deterministic QA.
- [ ] Human owner approved exact messages and batch scope.
- [ ] Platform limits and stop rules are recorded.
- [ ] Opt-out suppression path is tested.
- [ ] Outcome IDs and versions are stable.
- [ ] External adapter has idempotency and receipts.
