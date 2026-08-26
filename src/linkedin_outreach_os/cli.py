"""Deterministic controls for evidence-backed outreach campaigns."""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
import sys
import uuid
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable


ALLOWED_EVENTS = {
    "sent",
    "accepted",
    "opened",
    "replied",
    "positive_reply",
    "negative_reply",
    "qualified",
    "call_offered",
    "call_booked",
    "showed",
    "won",
    "lost",
    "opt_out",
}

ALLOWED_FIRST_TOUCH_POLICIES = {"conversation_first", "direct_offer"}

SCORE_FIELDS = {
    "icp_fit": 6,
    "trigger_strength": 4,
    "problem_alignment": 4,
    "proof_relevance": 2,
    "evidence_depth": 2,
    "warmth": 2,
}

MOTION_BY_SIGNAL = {
    "like": "warm_signal",
    "comment": "warm_signal",
    "follow": "warm_signal",
    "profile_view": "warm_signal",
    "connection": "warm_signal",
    "lead_magnet": "lead_magnet",
    "reactivation": "reactivation",
    "referral": "referral_partner",
    "partner": "referral_partner",
    "active_reply": "active_reply",
}

PERSONALIZATION_PURPOSES = {
    "personalization",
    "authority_observation",
    "trigger",
    "compliment",
    "proof",
    "personal_connection",
}

BANNED_PHRASES = {
    "i hope this message finds you well": "generic opener",
    "i came across your profile": "generic opener",
    "i'd love to pick your brain": "generic ask",
    "synergy": "corporate filler",
    "game-changer": "unsupported hype",
    "revolutionary": "unsupported hype",
    "the catch?": "AI-style question fragment",
    "the secret?": "AI-style question fragment",
    "the harsh reality?": "AI-style question fragment",
}

UNSUPPORTED_CLAIM_PATTERNS = {
    r"\bi(?:'ve| have) been following (?:you|your)\b": "long-term attention claim",
    r"\bi(?:'ve| have) always admired\b": "admiration claim",
    r"\bwe have (?:a )?mutual (?:friend|connection)\b": "mutual-connection claim",
    r"\bi remember when you\b": "personal-memory claim",
}

PLACEHOLDER_RE = re.compile(r"\[[A-Z][A-Z0-9 _-]{1,}\]|\{\{.+?\}\}|<[^>]+>")

CONVERSATION_FIRST_COMMERCIAL_PATTERNS = {
    r"\b(?:book|schedule)(?: a)? call\b": "call ask",
    r"\bcalendar(?: link)?\b": "calendar ask",
    r"\b(?:voice ai|automation|automate|roi|return on investment)\b": "solution or ROI language",
    r"\b(?:missed calls?|lost revenue|revenue leak)\b": "premature problem diagnosis",
    r"\b(?:our|my) (?:service|product|platform|solution|offer)\b": "sender offer",
    r"\b(?:we helped|our clients?|case study)\b": "premature proof",
}


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def read_json(path: Path) -> Any:
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(value, handle, indent=2, ensure_ascii=False)
        handle.write("\n")


def clamp_score(value: Any) -> float:
    try:
        parsed = float(value)
    except (TypeError, ValueError):
        return 0.0
    return max(0.0, min(5.0, parsed))


def truthy(value: Any) -> bool:
    return str(value).strip().lower() in {"1", "true", "yes", "y"}


def route_motion(signal_type: str) -> str:
    return MOTION_BY_SIGNAL.get(signal_type.strip().lower(), "cold_new_connection")


def priority_band(score: int, disqualified: bool) -> str:
    if disqualified:
        return "N0"
    if score >= 80:
        return "P0"
    if score >= 65:
        return "P1"
    if score >= 50:
        return "P2"
    return "N0"


def select_angle(row: dict[str, Any], motion: str) -> str:
    if motion == "lead_magnet":
        return "asset_intent"
    if motion == "reactivation":
        return "context_reactivation"
    if motion == "referral_partner":
        return "mutual_value"
    if clamp_score(row.get("trigger_strength")) >= 4:
        return "trigger_led"
    if clamp_score(row.get("proof_relevance")) >= 4:
        return "proof_led"
    if clamp_score(row.get("problem_alignment")) >= 4:
        return "problem_led"
    if clamp_score(row.get("warmth")) >= 4:
        return "relationship_led"
    return "hypothesis_led"


def parse_evidence_json(raw: str) -> list[dict[str, Any]]:
    if not raw.strip():
        return []
    try:
        value = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid evidence_json: {exc}") from exc
    if not isinstance(value, list):
        raise ValueError("evidence_json must be a JSON list")
    return value


def init_campaign(spec_path: Path, profiles_path: Path, out_dir: Path) -> dict[str, Any]:
    spec = read_json(spec_path)
    for required in ("campaign_id", "name", "objective", "offer"):
        if not str(spec.get(required, "")).strip():
            raise ValueError(f"Campaign spec is missing {required}")
    first_touch_policy = str(spec.get("first_touch_policy", "conversation_first")).strip()
    if first_touch_policy not in ALLOWED_FIRST_TOUCH_POLICIES:
        raise ValueError(f"Unsupported first_touch_policy: {first_touch_policy}")
    spec = dict(spec, first_touch_policy=first_touch_policy)

    rows: list[dict[str, Any]] = []
    queue: list[dict[str, Any]] = []
    segment_counts: dict[str, int] = defaultdict(int)
    seen_ids: set[str] = set()

    with profiles_path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        required_columns = {"profile_id", "name", "profile_url", "role_cluster", "problem_cluster"}
        missing = required_columns - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"Profiles CSV is missing columns: {', '.join(sorted(missing))}")
        for source in reader:
            profile_id = source["profile_id"].strip()
            if not profile_id:
                raise ValueError("Every profile needs profile_id")
            if profile_id in seen_ids:
                raise ValueError(f"Duplicate profile_id: {profile_id}")
            seen_ids.add(profile_id)

            disqualified = truthy(source.get("disqualified", ""))
            score = int(round(sum(clamp_score(source.get(field)) * weight for field, weight in SCORE_FIELDS.items())))
            motion = route_motion(source.get("signal_type", ""))
            band = priority_band(score, disqualified)
            angle_hint = select_angle(source, motion)
            angle_portfolio_required = first_touch_policy == "conversation_first" and motion == "cold_new_connection"
            segment_id = "|".join(
                value.strip().lower().replace(" ", "_") or "unknown"
                for value in (source.get("role_cluster", ""), source.get("problem_cluster", ""), motion)
            )
            evidence = parse_evidence_json(source.get("evidence_json", ""))
            research_status = "ready" if clamp_score(source.get("evidence_depth")) >= 3 and evidence else "research_required"
            row = dict(source)
            row.update(
                {
                    "fit_score": score,
                    "priority_band": band,
                    "motion": motion,
                    "segment_id": segment_id,
                    "angle_hint": angle_hint,
                    "angle_portfolio_required": str(angle_portfolio_required).lower(),
                    "research_status": research_status,
                    "disqualified": str(disqualified).lower(),
                }
            )
            rows.append(row)
            segment_counts[segment_id] += 1
            if band != "N0":
                queue.append(
                    {
                        "campaign_id": spec["campaign_id"],
                        "profile_id": profile_id,
                        "name": source["name"],
                        "profile_url": source["profile_url"],
                        "motion": motion,
                        "segment_id": segment_id,
                        "angle_hint": angle_hint,
                        "angle_portfolio_required": angle_portfolio_required,
                        "first_touch_policy": first_touch_policy,
                        "priority_band": band,
                        "research_status": research_status,
                        "evidence": evidence,
                    }
                )

    out_dir.mkdir(parents=True, exist_ok=True)
    output_fields = list(rows[0].keys()) if rows else []
    with (out_dir / "profiles_segmented.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=output_fields)
        writer.writeheader()
        writer.writerows(rows)

    state = {
        "schema_version": "1.0",
        "created_at": utc_now(),
        "spec": spec,
        "controls": {
            "human_approval_required_before_send": True,
            "unsupported_personalization_policy": "block",
            "opt_out_policy": "suppress_immediately",
            "learning_policy": "propose_only",
            "first_touch_policy": first_touch_policy,
            "cold_angle_portfolio_policy": "three_distinct_families_before_selection" if first_touch_policy == "conversation_first" else "not_required",
        },
        "counts": {
            "profiles": len(rows),
            "generation_queue": len(queue),
            "segments": len(segment_counts),
            "priority_bands": dict(sorted((band, sum(1 for row in rows if row["priority_band"] == band)) for band in {"P0", "P1", "P2", "N0"})),
        },
        "segments": dict(sorted(segment_counts.items())),
    }
    write_json(out_dir / "campaign_state.json", state)
    write_json(out_dir / "generation_queue.json", queue)
    return state


def evidence_index(bundle: dict[str, Any]) -> dict[str, dict[str, Any]]:
    index: dict[str, dict[str, Any]] = {}
    for item in bundle.get("evidence", []):
        evidence_id = str(item.get("id", "")).strip()
        if evidence_id:
            index[evidence_id] = item
    return index


def validate_bundle(bundle: dict[str, Any]) -> dict[str, Any]:
    errors: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []
    profile_id = str(bundle.get("profile_id") or bundle.get("name") or "unknown")
    evidence = evidence_index(bundle)
    first_touch_policy = str(bundle.get("first_touch_policy", "")).strip()
    portfolio = bundle.get("angle_portfolio", bundle.get("angles", []))

    if first_touch_policy == "conversation_first":
        if not evidence:
            errors.append({"code": "NO_PORTFOLIO_EVIDENCE", "message": "Conversation-first angle portfolios need an evidence ledger"})
        if not isinstance(portfolio, list) or len(portfolio) < 3:
            errors.append({"code": "ANGLE_PORTFOLIO_REQUIRED", "message": "Conversation-first cold outreach needs at least three angle candidates"})
        else:
            families = [str(angle.get("family", "")).strip() for angle in portfolio]
            if "" in families or len(set(families)) < 3:
                errors.append({"code": "FALSE_ANGLE_DIVERSITY", "message": "Use at least three distinct evidence or curiosity families"})
            recommended_ids = [str(angle.get("angle_id", "")) for angle in portfolio if angle.get("recommended") is True]
            selected_id = str(bundle.get("recommended_angle_id", "")).strip()
            if len(recommended_ids) != 1 or (selected_id and recommended_ids[0] != selected_id):
                errors.append({"code": "INVALID_RECOMMENDATION", "message": "Mark exactly one portfolio angle as recommended and keep its ID consistent"})
            for angle_index, angle in enumerate(portfolio, start=1):
                angle_id = str(angle.get("angle_id", f"angle-{angle_index}"))
                text = str(angle.get("message", angle.get("text", ""))).strip()
                cited_ids = {str(value) for value in angle.get("evidence_ids", [])}
                context = {"angle_index": angle_index, "angle_id": angle_id}
                if not text:
                    errors.append({**context, "code": "EMPTY_ANGLE", "message": "Angle message is empty"})
                    continue
                if PLACEHOLDER_RE.search(text):
                    errors.append({**context, "code": "UNRESOLVED_PLACEHOLDER", "message": "Angle contains an unresolved placeholder"})
                if not cited_ids:
                    errors.append({**context, "code": "UNCITED_ANGLE", "message": "Each personalized angle needs at least one evidence ID"})
                missing_ids = cited_ids - set(evidence)
                if missing_ids:
                    errors.append({**context, "code": "MISSING_EVIDENCE", "message": f"Unknown evidence IDs: {', '.join(sorted(missing_ids))}"})
                if text.count("?") > 1:
                    errors.append({**context, "code": "MULTIPLE_QUESTIONS", "message": "Ask at most one easy question in a first touch"})
                if "—" in text:
                    warnings.append({**context, "code": "EM_DASH", "message": "Replace the em dash with spoken punctuation"})
                if len(text) > 450:
                    warnings.append({**context, "code": "LONG_MESSAGE", "message": "First touch is over 450 characters"})
                lowered = text.lower()
                for pattern, reason in CONVERSATION_FIRST_COMMERCIAL_PATTERNS.items():
                    if re.search(pattern, lowered):
                        errors.append({**context, "code": "PREMATURE_COMMERCIAL_INTENT", "message": f"Remove {reason} from the conversation-first opener"})

    messages = bundle.get("messages", [])
    if not isinstance(messages, list) or not messages:
        if not portfolio:
            errors.append({"code": "NO_MESSAGES", "message": "Bundle contains no messages"})
        return {"profile_id": profile_id, "valid": not errors, "errors": errors, "warnings": warnings}

    prior_purposes: set[str] = set()
    for index, message in enumerate(messages, start=1):
        text = str(message.get("text", "")).strip()
        purpose = str(message.get("purpose", "")).strip()
        cited_ids = {str(value) for value in message.get("evidence_ids", [])}
        context = {"message_index": index, "purpose": purpose}
        if not text:
            errors.append({**context, "code": "EMPTY_MESSAGE", "message": "Message is empty"})
            continue
        if PLACEHOLDER_RE.search(text):
            errors.append({**context, "code": "UNRESOLVED_PLACEHOLDER", "message": "Message contains an unresolved placeholder"})
        if "—" in text:
            warnings.append({**context, "code": "EM_DASH", "message": "Replace the em dash with spoken punctuation"})
        if text.count("?") > 1:
            errors.append({**context, "code": "MULTIPLE_QUESTIONS", "message": "Ask one business question at a time"})
        if len(text) > 450:
            warnings.append({**context, "code": "LONG_MESSAGE", "message": "Message is over 450 characters"})
        lowered = text.lower()
        for phrase, reason in BANNED_PHRASES.items():
            if phrase in lowered:
                warnings.append({**context, "code": "BANNED_PHRASE", "message": f"Remove {reason}: {phrase}"})
        for pattern, claim in UNSUPPORTED_CLAIM_PATTERNS.items():
            if re.search(pattern, lowered) and not cited_ids:
                errors.append({**context, "code": "UNSUPPORTED_CLAIM", "message": f"Evidence required for {claim}"})
        missing_ids = cited_ids - set(evidence)
        if missing_ids:
            errors.append({**context, "code": "MISSING_EVIDENCE", "message": f"Unknown evidence IDs: {', '.join(sorted(missing_ids))}"})
        if purpose in PERSONALIZATION_PURPOSES and not cited_ids:
            errors.append({**context, "code": "UNCITED_PERSONALIZATION", "message": f"{purpose} requires evidence IDs"})
        if purpose == "personal_connection" and cited_ids:
            if not any(evidence[item].get("type") == "personal_connection" for item in cited_ids if item in evidence):
                errors.append({**context, "code": "FALSE_CONNECTION", "message": "Personal connection needs personal_connection evidence"})
        if purpose == "call_ask" and not ({"business_question", "qualification", "high_intent"} & prior_purposes):
            warnings.append({**context, "code": "EARLY_CALL_ASK", "message": "Call ask appears before discovery or explicit high intent"})
        prior_purposes.add(purpose)

    return {"profile_id": profile_id, "valid": not errors, "errors": errors, "warnings": warnings}


def validate_messages(input_path: Path) -> dict[str, Any]:
    payload = read_json(input_path)
    if isinstance(payload, dict):
        bundles = payload.get("bundles", payload.get("prospects", []))
        root_policy = str(payload.get("first_touch_policy", "")).strip()
        if root_policy:
            bundles = [dict(bundle, first_touch_policy=bundle.get("first_touch_policy", root_policy)) for bundle in bundles]
    else:
        bundles = payload
    if not isinstance(bundles, list):
        raise ValueError("Input must be a list or an object with a bundles or prospects list")
    results = [validate_bundle(bundle) for bundle in bundles]
    return {
        "valid": all(item["valid"] for item in results),
        "bundle_count": len(results),
        "error_count": sum(len(item["errors"]) for item in results),
        "warning_count": sum(len(item["warnings"]) for item in results),
        "results": results,
    }


def validate_dossier(input_path: Path) -> dict[str, Any]:
    payload = read_json(input_path)
    dossiers = payload if isinstance(payload, list) else payload.get("dossiers", [])
    results = []
    for dossier in dossiers:
        errors = []
        for field in ("profile_id", "profile_url", "researched_at", "facts"):
            if not dossier.get(field):
                errors.append(f"missing {field}")
        facts = dossier.get("facts", [])
        for index, fact in enumerate(facts, start=1):
            if not fact.get("id") or not fact.get("text") or not fact.get("url"):
                errors.append(f"fact {index} needs id, text, and url")
            if fact.get("confidence") not in {"high", "medium", "low"}:
                errors.append(f"fact {index} needs confidence high, medium, or low")
        results.append({"profile_id": dossier.get("profile_id"), "valid": not errors, "errors": errors})
    return {"valid": all(item["valid"] for item in results), "results": results}


def append_outcome(ledger_path: Path, event_path: Path) -> dict[str, Any]:
    event = read_json(event_path)
    for field in ("campaign_id", "profile_id", "event", "occurred_at"):
        if not str(event.get(field, "")).strip():
            raise ValueError(f"Outcome event is missing {field}")
    if event["event"] not in ALLOWED_EVENTS:
        raise ValueError(f"Unsupported event: {event['event']}")
    event.setdefault("event_id", str(uuid.uuid4()))
    event.setdefault("recorded_at", utc_now())
    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    with ledger_path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(event, ensure_ascii=False) + "\n")
    return event


def read_ledger(path: Path) -> list[dict[str, Any]]:
    events = []
    if not path.exists():
        return events
    with path.open(encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            if line.strip():
                try:
                    events.append(json.loads(line))
                except json.JSONDecodeError as exc:
                    raise ValueError(f"Invalid JSONL at line {line_number}: {exc}") from exc
    return events


def wilson_interval(successes: int, trials: int, z: float = 1.96) -> tuple[float, float]:
    if trials == 0:
        return (0.0, 0.0)
    p = successes / trials
    denominator = 1 + z * z / trials
    center = (p + z * z / (2 * trials)) / denominator
    margin = z * math.sqrt((p * (1 - p) + z * z / (4 * trials)) / trials) / denominator
    return (max(0.0, center - margin), min(1.0, center + margin))


def make_report(ledger_path: Path, min_sends: int) -> dict[str, Any]:
    events = read_ledger(ledger_path)
    groups: dict[tuple[str, str], dict[str, set[str]]] = defaultdict(lambda: defaultdict(set))
    for event in events:
        key = (str(event.get("segment_id", "unknown")), str(event.get("angle_id", "unknown")))
        groups[key][str(event.get("event"))].add(str(event.get("profile_id")))

    results = []
    for (segment_id, angle_id), counts in sorted(groups.items()):
        sent = len(counts["sent"])
        replied = len(counts["replied"] | counts["positive_reply"] | counts["negative_reply"])
        positive = len(counts["positive_reply"])
        calls = len(counts["call_booked"])
        reply_ci = wilson_interval(replied, sent)
        posterior_positive = (positive + 1) / (sent + 2) if sent else 0.0
        if sent < min_sends:
            recommendation = "hold_for_sample"
        elif replied / sent >= 0.25 and positive / sent >= 0.12:
            recommendation = "scale_candidate"
        elif replied / sent < 0.08:
            recommendation = "retire_candidate"
        else:
            recommendation = "iterate_candidate"
        results.append(
            {
                "segment_id": segment_id,
                "angle_id": angle_id,
                "sent": sent,
                "replied": replied,
                "positive_replies": positive,
                "calls_booked": calls,
                "reply_rate": round(replied / sent, 4) if sent else 0.0,
                "positive_reply_rate": round(positive / sent, 4) if sent else 0.0,
                "call_booking_rate": round(calls / sent, 4) if sent else 0.0,
                "reply_rate_wilson_95": [round(value, 4) for value in reply_ci],
                "positive_reply_beta_mean": round(posterior_positive, 4),
                "recommendation": recommendation,
                "requires_human_approval": True,
            }
        )
    return {
        "generated_at": utc_now(),
        "event_count": len(events),
        "minimum_sends": min_sends,
        "policy": "Recommendations propose prompt or angle changes; they never mutate a live campaign.",
        "groups": results,
    }


def print_json(value: Any) -> None:
    json.dump(value, sys.stdout, indent=2, ensure_ascii=False)
    sys.stdout.write("\n")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="outreach-os")
    subparsers = parser.add_subparsers(dest="command", required=True)

    init_parser = subparsers.add_parser("init-campaign", help="Score, segment, and route a profile batch")
    init_parser.add_argument("--spec", type=Path, required=True)
    init_parser.add_argument("--profiles", type=Path, required=True)
    init_parser.add_argument("--out", type=Path, required=True)

    validate_parser = subparsers.add_parser("validate-messages", help="Run the message evidence and quality gate")
    validate_parser.add_argument("--input", type=Path, required=True)

    dossier_parser = subparsers.add_parser("validate-dossier", help="Validate Agent Reach research dossiers")
    dossier_parser.add_argument("--input", type=Path, required=True)

    outcome_parser = subparsers.add_parser("log-outcome", help="Append a campaign outcome event")
    outcome_parser.add_argument("--ledger", type=Path, required=True)
    outcome_parser.add_argument("--event-file", type=Path, required=True)

    report_parser = subparsers.add_parser("report", help="Propose learning decisions from an outcome ledger")
    report_parser.add_argument("--ledger", type=Path, required=True)
    report_parser.add_argument("--min-sends", type=int, default=20)
    report_parser.add_argument("--out", type=Path)
    return parser


def main(argv: Iterable[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)
    try:
        if args.command == "init-campaign":
            result = init_campaign(args.spec, args.profiles, args.out)
        elif args.command == "validate-messages":
            result = validate_messages(args.input)
        elif args.command == "validate-dossier":
            result = validate_dossier(args.input)
        elif args.command == "log-outcome":
            result = append_outcome(args.ledger, args.event_file)
        elif args.command == "report":
            result = make_report(args.ledger, args.min_sends)
            if args.out:
                write_json(args.out, result)
        else:
            parser.error("Unknown command")
            return 2
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        parser.exit(2, f"error: {exc}\n")
    print_json(result)
    if args.command in {"validate-messages", "validate-dossier"} and not result["valid"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
