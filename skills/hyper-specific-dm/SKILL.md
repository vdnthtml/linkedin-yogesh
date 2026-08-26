---
name: hyper-specific-dm
description: Research, draft, critique, and route evidence-backed LinkedIn DMs, cold outreach, warm replies, reactivations, follow-ups, email openers, and call-booking conversations. Use when the user gives a prospect profile or research dossier and wants a hyper-specific opener, message sequence, reply, qualification path, objection handling, or conversion-focused conversation.
---

# Hyper-Specific DM

Write like a present human who noticed something real. Specificity must come from evidence, not invention.

## Workflow

1. Confirm the campaign contract and prospect motion. If missing, use `$outreach-campaign-architect` first.
2. Read [dm-doctrine.md](references/dm-doctrine.md).
3. Build a fact ledger: claim, source URL, observed date, confidence, and allowed use.
4. Read [conversation-corpus-patterns.md](references/conversation-corpus-patterns.md) when writing a cold first touch, building variants, or repairing copy that feels templated.
5. Build an angle portfolio before choosing copy. Generate at least three distinct conversational doors from different evidence or curiosity families. Reject paraphrases of the same question.
6. Select the angle most likely to earn a natural reply, not the angle closest to the offer. For `conversation_first` campaigns, keep the offer, diagnosis, proof, and call out of the first touch.
7. Draft the current message only. Also provide the next-branch logic when the user asks for a sequence or automation.
8. Use [conversation-routing.md](references/conversation-routing.md) to respond to active conversations.
9. Use [channel-adapters.md](references/channel-adapters.md) when LinkedIn is not the only channel.
10. Run [quality-gate.md](references/quality-gate.md). Block unsupported personalization, premature selling, and false angle diversity.
11. Present drafts for approval. Do not send or activate automation unless the user explicitly authorizes that external action.

## Output contract

For each prospect, provide:

- `motion` and `intent_state`;
- `angle_portfolio` with at least three distinct angle families for a cold first touch;
- `best_angle` and why it is the best conversational entry, not merely the best offer bridge;
- `evidence_used` with source IDs;
- `message_now` as separate bubbles when using a micro-burst;
- `commercial_bridge_later`, clearly separated from the first touch;
- `next_if_positive`, `next_if_neutral`, `next_if_negative` when sequence logic is requested;
- `confidence` and `risk_flags`;
- `do_not_send` when evidence or fit is insufficient.

## Non-negotiables

- Ask at most one easy-to-answer question in a first-touch variant. It does not need to be a business diagnosis.
- Do not stack praise, pitch, proof, diagnosis, and a calendar link in the opener.
- In a `conversation_first` motion, do not mention the sender's product, service category, proof, ROI, automation, missed-revenue hypothesis, or call in the first touch.
- Three variants must differ in evidence or curiosity family, not just wording.
- Do not claim shared history, fandom, admiration, mutual connections, or results without evidence.
- Mirror the prospect's vocabulary and message length once they reply.
- Do not push a call until there is explicit interest, a useful diagnosis, or enough discovery to explain why a call helps.
- A personal reference is optional. A fake personal reference is disqualifying.
- Preserve honest awkwardness and spoken rhythm; remove generic AI polish.
