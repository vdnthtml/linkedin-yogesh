# Quick Start

This walkthrough takes the repository from a fresh clone to a validated, draft-only campaign. It performs no external outreach.

## 1. Install

```bash
git clone https://github.com/vdnthtml/linkedin-yogesh.git
cd linkedin-yogesh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
```

Confirm the CLI:

```bash
outreach-os --help
```

## 2. Define the campaign

Copy the example:

```bash
cp examples/campaign.json campaign.json
```

Set:

- the real objective and success event;
- the offer and delivery constraints;
- the proof inventory—empty is safer than invented proof;
- the ICP and exclusions;
- `first_touch_policy`;
- approval owner, volume, and stop conditions.

Use `conversation_first` for cold outreach unless a direct offer was deliberately approved.

## 3. Prepare profiles

Copy the profile fixture:

```bash
cp examples/profiles.csv profiles.csv
```

Required columns:

```text
profile_id,name,profile_url,role_cluster,problem_cluster
```

Score fields are 0–5. Mark explicit bad fits or opt-outs as disqualified. Put public evidence in the JSON-encoded `evidence_json` column or leave it empty so the profile routes to research.

## 4. Initialize the campaign

```bash
outreach-os init-campaign \
  --spec campaign.json \
  --profiles profiles.csv \
  --out campaign-runs/my-campaign
```

Outputs:

- `campaign_state.json`
- `profiles_segmented.csv`
- `generation_queue.json`

Review N0 exclusions and research-required rows before writing copy.

## 5. Research eligible profiles

Research is an adapter boundary. Use authorized public sources or a configured research tool and normalize results into the dossier contract.

Do not:

- claim authenticated LinkedIn access when only public search was used;
- collect sensitive personal data;
- invent a shared interest or relationship;
- turn an inference into an observed fact.

Validate:

```bash
outreach-os validate-dossier --input examples/research_dossier.json
```

## 6. Generate the angle portfolio

For each cold `conversation_first` prospect, produce at least three different families. Use [`examples/conversation_first_portfolio.json`](../examples/conversation_first_portfolio.json) as the contract.

Each portfolio needs:

- a stable prospect/profile ID;
- `recommended_angle_id`;
- at least three candidates;
- a distinct `family` for each candidate;
- exactly one `recommended: true`;
- one first-touch message per candidate;
- at least one valid evidence ID per candidate;
- a separate later commercial bridge in working data.

Validate:

```bash
outreach-os validate-messages \
  --input examples/conversation_first_portfolio.json
```

## 7. Human review

The approval owner checks:

- Is every personalized claim sourced?
- Would the source feel appropriate if the prospect inspected it?
- Are the angles genuinely different?
- Is the selected opener easy to answer?
- Is the sender's product absent from a conversation-first opener?
- Does slang match the sender rather than simulate humanity?
- Is the later commercial bridge conditional on something the prospect might actually say?

Nothing in this repository sends the message.

## 8. Route replies

Once a real reply exists:

1. answer any direct question;
2. respond to what the person actually said;
3. mirror their length and energy;
4. stay with a substantive answer before steering;
5. use one next question;
6. offer an asset, proof, or call only when it helps now.

Use the `hyper-specific-dm` skill's conversation-routing reference for state-specific branches.

## 9. Log outcomes

After an authorized external workflow records an event:

```bash
outreach-os log-outcome \
  --ledger campaign-runs/my-campaign/outcomes.jsonl \
  --event-file examples/outcome.json
```

The ledger is append-only.

## 10. Produce a learning report

```bash
outreach-os report \
  --ledger campaign-runs/my-campaign/outcomes.jsonl \
  --min-sends 20 \
  --out campaign-runs/my-campaign/learning_report.json
```

The report proposes a decision. It does not change the live campaign.

## 11. Install the skills in Codex

```bash
mkdir -p "$HOME/.codex/skills"
ln -s "$PWD/skills/outreach-campaign-architect" "$HOME/.codex/skills/outreach-campaign-architect"
ln -s "$PWD/skills/hyper-specific-dm" "$HOME/.codex/skills/hyper-specific-dm"
ln -s "$PWD/skills/linkedin-content-magnet" "$HOME/.codex/skills/linkedin-content-magnet"
```

If those destinations already exist, inspect them before replacing anything.

## 12. Run validation

```bash
python -m unittest discover -s tests -v
python -m json.tool manifest.json >/dev/null
```

The official Codex Skill Creator validator can also be run against each folder when it is available in your environment.
