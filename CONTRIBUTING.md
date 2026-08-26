# Contributing

## Principles

Changes must preserve:

- evidence-backed personalization;
- separation of fact and hypothesis;
- human approval before external effects;
- immediate opt-out suppression;
- append-only outcomes;
- no silent campaign or prompt mutation;
- honest description of research access;
- no private prospect data or authenticated session material in fixtures.

## Development setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
python -m unittest discover -s tests -v
```

## Change checklist

1. Add or update a failure fixture for every new guardrail.
2. Add a passing fixture for the intended behavior.
3. Update the relevant schema and operating documentation.
4. Keep examples synthetic.
5. Run the unit suite and JSON validation.
6. Run the official skill validator for any changed skill.
7. Confirm no credential, cookie, private export, or generated campaign run is staged.

## Commit scope

Prefer one coherent change per commit. Describe the behavior and control that changed rather than only the files touched.
