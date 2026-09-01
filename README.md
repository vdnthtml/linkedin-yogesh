# LinkedIn Yogesh — Human-First Outreach Intelligence OS

[![CI](https://github.com/vdnthtml/linkedin-yogesh/actions/workflows/ci.yml/badge.svg)](https://github.com/vdnthtml/linkedin-yogesh/actions/workflows/ci.yml)

An evidence-backed system for researching profiles, segmenting prospect batches, generating genuinely different conversation angles, validating outreach, routing replies, and learning from outcomes without silently mutating live campaigns.

This repository contains the reusable system behind the LinkedIn DM, content, lead-magnet, and campaign workflows. It does **not** contain private prospect exports, authenticated browser state, raw conversation screenshots, credentials, or live sending automation.

## The central idea

Most “personalized” outreach still follows one template:

```text
I saw X about you → therefore you probably have Y problem → want to discuss my solution?
```

This system deliberately separates **conversational entry** from **commercial routing**.

For a cold `conversation_first` campaign, it requires at least three materially different angle families for each prospect, selects the angle most likely to earn a natural reply, and blocks product language, proof, ROI, diagnosis, calendar links, and call asks from the first touch.

The commercial objective still exists. It is stored separately and introduced only when the prospect's reply creates a legitimate path.

## What is included

| Component | Responsibility |
|---|---|
| `outreach-campaign-architect` | Campaign contract, motion classification, scoring, segmentation, research queues, angle portfolios, experiments, and approval gates |
| `hyper-specific-dm` | Evidence ledger, three-angle generation, human-first opener selection, reply routing, commercial bridge, and message QA |
| `linkedin-content-magnet` | Narrative hooks, human writing controls, lead magnets, giveaway packaging, and comment-to-DM bridges |
| `sevensense-concise-dm` | SevenSense-specific, short problem-led LinkedIn messages and follow-ups that are easy to read and answer |
| `outreach-os` CLI | Deterministic campaign initialization, dossier validation, message/portfolio validation, append-only outcomes, and learning reports |

## Architecture

```text
campaign contract + authority boundary
                  ↓
        classify prospect motion
                  ↓
 public research → evidence ledger → evidence gate
                  ↓
       score + segment + priority band
                  ↓
    build 3+ materially different angles
                  ↓
 select conversational entry + keep commercial bridge separate
                  ↓
 deterministic QA → human approval → external execution
                  ↓
 append-only outcomes → uncertainty-aware recommendation
                  ↓
          human-approved next version
```

Read [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the full design, contracts, trust boundaries, and extension points.

## Quick start

Requirements: Python 3.10 or newer. The runtime has no third-party Python dependencies.

```bash
git clone https://github.com/vdnthtml/linkedin-yogesh.git
cd linkedin-yogesh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
```

Initialize a sanitized example campaign:

```bash
outreach-os init-campaign \
  --spec examples/campaign.json \
  --profiles examples/profiles.csv \
  --out campaign-runs/demo
```

Validate a research dossier and a human-first angle portfolio:

```bash
outreach-os validate-dossier --input examples/research_dossier.json
outreach-os validate-messages --input examples/conversation_first_portfolio.json
```

Run the tests:

```bash
python -m unittest discover -s tests -v
```

The complete walkthrough is in [docs/QUICKSTART.md](docs/QUICKSTART.md).

## Use the Codex skills

The folders under [`skills/`](skills) are portable Codex skills. Link or copy the ones you need into your personal Codex skills directory:

```bash
ln -s "$PWD/skills/outreach-campaign-architect" "$HOME/.codex/skills/outreach-campaign-architect"
ln -s "$PWD/skills/hyper-specific-dm" "$HOME/.codex/skills/hyper-specific-dm"
ln -s "$PWD/skills/linkedin-content-magnet" "$HOME/.codex/skills/linkedin-content-magnet"
ln -s "$PWD/skills/sevensense-concise-dm" "$HOME/.codex/skills/sevensense-concise-dm"
```

Then ask Codex to:

```text
Use $outreach-campaign-architect to segment these profiles and create the campaign contract.
Use $hyper-specific-dm to build three distinct conversational angles for each eligible profile.
Use $sevensense-concise-dm to turn verified SevenSense context into a short, clear LinkedIn DM or follow-up.
Use $linkedin-content-magnet to design a lead magnet and its comment-to-DM bridge.
```

Agent Reach is an optional research layer and is not vendored into this repository. Public-web research must be described honestly; it must never be presented as authenticated LinkedIn scraping.

## First-touch policies

### `conversation_first`

Default for a cold new connection when trust is low.

- Goal: earn a genuine second message.
- Requires: three distinct angle families.
- Allows: one exact public observation and one low-work question.
- Blocks: product/service language, proof, ROI, automation, pain diagnosis, calendar, and call asks.

### `direct_offer`

Allowed only when explicitly approved in the campaign contract and supported by a strong offer, proof, audience match, and risk reversal. It must not masquerade as casual conversation.

Warm signals, lead-magnet requests, referrals, reactivations, and active replies use their real context rather than pretending to be cold.

## Fixed controls and learnable variables

| Fixed controls | Learnable variables |
|---|---|
| evidence provenance | angle family by segment |
| no fabricated relationships or results | micro-burst vs combined form |
| no sensitive targeting | question shape and phrasing |
| immediate opt-out suppression | asset/proof selection after relevance |
| human approval before external effects | follow-up timing |
| append-only outcome history | qualification and call language |
| no silent prompt mutation | channel sequence |

## Repository map

```text
.
├── manifest.json                   # Machine-readable component and authority manifest
├── src/linkedin_outreach_os/       # Deterministic Python engine
├── skills/                         # Portable Codex skills, including SevenSense-specific DM guidance
├── examples/                       # Sanitized campaign, profile, dossier, message, and event fixtures
├── tests/                          # Unit and failure-mode tests
├── docs/
│   ├── ARCHITECTURE.md             # System design and data flow
│   ├── QUICKSTART.md               # End-to-end operator walkthrough
│   ├── OPERATING_MANUAL.md         # Daily campaign SOP
│   ├── SCHEMAS.md                  # Input/output contracts
│   ├── COFOUNDER_HANDOFF.md        # Non-technical overview
│   └── SOURCE_LEDGER.md            # Corpus provenance without raw private assets
└── .github/workflows/ci.yml        # Automated test workflow
```

## Safety and authority boundary

The package may prepare research, segmentation, drafts, content, review packets, and learning recommendations. It has no standing authority to:

- send a DM or email;
- create a connection request or comment;
- activate browser or outreach automation;
- import cookies or credentials;
- assert unsupported proof or buying intent;
- target sensitive personal traits;
- alter a live prompt or campaign from performance data.

External actions require an explicit operator-approved scope and platform-specific safety checks.

## Validation

The included suite covers:

- scoring, segmentation, and N0/no-send routing;
- evidence requirements for personalization;
- fabricated relationship and question-stack blocking;
- real three-family angle diversity;
- premature commercial-intent blocking;
- valid conversation-first portfolio acceptance;
- research-dossier provenance;
- append-only outcome logging and uncertainty-aware reports.

## What this system does not promise

No system can guarantee a reply from every prospect. “Always a hit” is operationalized here as: always truthful, relevant, reviewable, non-invasive, and capable of teaching the next version—not as a fabricated 100% conversion claim.

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [Quick start](docs/QUICKSTART.md)
- [Operating manual](docs/OPERATING_MANUAL.md)
- [Schemas](docs/SCHEMAS.md)
- [Cofounder handoff](docs/COFOUNDER_HANDOFF.md)
- [Source ledger](docs/SOURCE_LEDGER.md)
- [Changelog](CHANGELOG.md)
- [Contributing](CONTRIBUTING.md)

## Source-material boundary

The architecture was synthesized from user-supplied playbooks, transcripts, and 74 real conversation screenshots. Raw source files are intentionally excluded for privacy, copyright, and portability. The repository includes derived rules, provenance hashes, sanitized examples, and deterministic controls.
