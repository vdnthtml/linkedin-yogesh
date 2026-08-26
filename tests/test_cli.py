import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from linkedin_outreach_os.cli import (  # noqa: E402
    append_outcome,
    init_campaign,
    make_report,
    validate_dossier,
    validate_messages,
)


class OutreachOSTest(unittest.TestCase):
    def test_campaign_scoring_segmentation_and_no_send(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            spec = root / "campaign.json"
            profiles = root / "profiles.csv"
            out = root / "run"
            spec.write_text(
                json.dumps(
                    {
                        "campaign_id": "c1",
                        "name": "Test",
                        "objective": "Qualified calls",
                        "offer": {"outcome": "pipeline"},
                    }
                ),
                encoding="utf-8",
            )
            fields = [
                "profile_id",
                "name",
                "profile_url",
                "role_cluster",
                "problem_cluster",
                "signal_type",
                "icp_fit",
                "trigger_strength",
                "problem_alignment",
                "proof_relevance",
                "evidence_depth",
                "warmth",
                "disqualified",
                "evidence_json",
            ]
            with profiles.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=fields)
                writer.writeheader()
                writer.writerow(
                    {
                        "profile_id": "p1",
                        "name": "A",
                        "profile_url": "https://example.com/a",
                        "role_cluster": "agency_founder",
                        "problem_cluster": "pipeline",
                        "signal_type": "comment",
                        "icp_fit": 5,
                        "trigger_strength": 4,
                        "problem_alignment": 5,
                        "proof_relevance": 3,
                        "evidence_depth": 4,
                        "warmth": 4,
                        "disqualified": "false",
                        "evidence_json": json.dumps([{"id": "e1", "url": "https://example.com/post"}]),
                    }
                )
                writer.writerow(
                    {
                        "profile_id": "p2",
                        "name": "B",
                        "profile_url": "https://example.com/b",
                        "role_cluster": "student",
                        "problem_cluster": "career",
                        "signal_type": "cold",
                        "icp_fit": 1,
                        "disqualified": "true",
                        "evidence_json": "[]",
                    }
                )

            state = init_campaign(spec, profiles, out)
            self.assertEqual(state["counts"]["profiles"], 2)
            self.assertEqual(state["counts"]["generation_queue"], 1)
            with (out / "profiles_segmented.csv").open(encoding="utf-8") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(rows[0]["motion"], "warm_signal")
            self.assertEqual(rows[0]["priority_band"], "P0")
            self.assertEqual(rows[0]["angle_hint"], "trigger_led")
            self.assertEqual(rows[0]["angle_portfolio_required"], "false")
            self.assertEqual(rows[1]["priority_band"], "N0")

    def test_cold_conversation_first_requires_angle_portfolio(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            spec = root / "campaign.json"
            profiles = root / "profiles.csv"
            out = root / "run"
            spec.write_text(
                json.dumps(
                    {
                        "campaign_id": "c2",
                        "name": "Cold test",
                        "objective": "Conversations",
                        "first_touch_policy": "conversation_first",
                        "offer": {"outcome": "pipeline"},
                    }
                ),
                encoding="utf-8",
            )
            with profiles.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(
                    handle,
                    fieldnames=[
                        "profile_id", "name", "profile_url", "role_cluster", "problem_cluster",
                        "signal_type", "icp_fit", "trigger_strength", "problem_alignment",
                        "proof_relevance", "evidence_depth", "warmth", "disqualified", "evidence_json",
                    ],
                )
                writer.writeheader()
                writer.writerow(
                    {
                        "profile_id": "p1", "name": "A", "profile_url": "https://example.com/a",
                        "role_cluster": "owner", "problem_cluster": "pipeline", "signal_type": "cold",
                        "icp_fit": 5, "trigger_strength": 3, "problem_alignment": 4,
                        "proof_relevance": 2, "evidence_depth": 3, "warmth": 0,
                        "disqualified": "false", "evidence_json": json.dumps([{"id": "e1", "url": "https://example.com"}]),
                    }
                )

            state = init_campaign(spec, profiles, out)
            queue = json.loads((out / "generation_queue.json").read_text(encoding="utf-8"))
            self.assertEqual(state["controls"]["first_touch_policy"], "conversation_first")
            self.assertTrue(queue[0]["angle_portfolio_required"])
            self.assertEqual(queue[0]["angle_hint"], "problem_led")

    def test_campaign_rejects_unknown_first_touch_policy(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            spec = root / "campaign.json"
            profiles = root / "profiles.csv"
            spec.write_text(
                json.dumps({"campaign_id": "c3", "name": "Bad", "objective": "Replies", "offer": {"outcome": "x"}, "first_touch_policy": "stealth_pitch"}),
                encoding="utf-8",
            )
            profiles.write_text("profile_id,name,profile_url,role_cluster,problem_cluster\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Unsupported first_touch_policy"):
                init_campaign(spec, profiles, root / "run")

    def test_message_validator_accepts_supported_personalization(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "messages.json"
            path.write_text(
                json.dumps(
                    [
                        {
                            "profile_id": "p1",
                            "evidence": [{"id": "e1", "type": "recent_post"}],
                            "messages": [
                                {
                                    "purpose": "personalization",
                                    "text": "saw your post about moving beyond referrals. sharp point",
                                    "evidence_ids": ["e1"],
                                },
                                {
                                    "purpose": "business_question",
                                    "text": "are you testing LinkedIn for that rn?",
                                    "evidence_ids": [],
                                },
                            ],
                        }
                    ]
                ),
                encoding="utf-8",
            )
            result = validate_messages(path)
            self.assertTrue(result["valid"])
            self.assertEqual(result["error_count"], 0)

    def test_message_validator_blocks_uncited_claims_and_question_stacks(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "messages.json"
            path.write_text(
                json.dumps(
                    [
                        {
                            "profile_id": "p1",
                            "evidence": [],
                            "messages": [
                                {
                                    "purpose": "personal_connection",
                                    "text": "I've always admired your work. want leads? open to a call?",
                                    "evidence_ids": [],
                                }
                            ],
                        }
                    ]
                ),
                encoding="utf-8",
            )
            result = validate_messages(path)
            codes = {error["code"] for error in result["results"][0]["errors"]}
            self.assertFalse(result["valid"])
            self.assertIn("MULTIPLE_QUESTIONS", codes)
            self.assertIn("UNSUPPORTED_CLAIM", codes)
            self.assertIn("UNCITED_PERSONALIZATION", codes)

    def test_conversation_first_requires_real_angle_diversity_and_blocks_pitch(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "portfolio.json"
            path.write_text(
                json.dumps(
                    {
                        "first_touch_policy": "conversation_first",
                        "prospects": [
                            {
                                "profile_id": "p1",
                                "recommended_angle_id": "a1",
                                "evidence": [{"id": "e1", "type": "public_profile"}],
                                "angles": [
                                    {"angle_id": "a1", "family": "origin_story", "recommended": True, "message": "what made you start it?", "evidence_ids": ["e1"]},
                                    {"angle_id": "a2", "family": "origin_story", "recommended": False, "message": "why did you start it?", "evidence_ids": ["e1"]},
                                    {"angle_id": "a3", "family": "recent_moment", "recommended": False, "message": "open to a call about our service?", "evidence_ids": ["e1"]},
                                ],
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            result = validate_messages(path)
            codes = {error["code"] for error in result["results"][0]["errors"]}
            self.assertFalse(result["valid"])
            self.assertIn("FALSE_ANGLE_DIVERSITY", codes)
            self.assertIn("PREMATURE_COMMERCIAL_INTENT", codes)

    def test_conversation_first_accepts_three_human_first_angles(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "portfolio.json"
            path.write_text(
                json.dumps(
                    {
                        "first_touch_policy": "conversation_first",
                        "prospects": [
                            {
                                "profile_id": "p1",
                                "recommended_angle_id": "a1",
                                "evidence": [
                                    {"id": "e1", "type": "public_profile"},
                                    {"id": "e2", "type": "recent_post"},
                                    {"id": "e3", "type": "company_page"},
                                ],
                                "angles": [
                                    {"angle_id": "a1", "family": "origin_story", "recommended": True, "message": "Mike\n\nwhat made you start it?", "evidence_ids": ["e1"]},
                                    {"angle_id": "a2", "family": "recent_moment", "recommended": False, "message": "saw the new shop\n\ndid it happen faster than expected?", "evidence_ids": ["e2"]},
                                    {"angle_id": "a3", "family": "craft_curiosity", "recommended": False, "message": "you talk a lot about humidity\n\ndo homeowners ask about that first?", "evidence_ids": ["e3"]},
                                ],
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            result = validate_messages(path)
            self.assertTrue(result["valid"])
            self.assertEqual(result["error_count"], 0)

    def test_conversation_first_blocks_uncited_angle(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "portfolio.json"
            path.write_text(
                json.dumps(
                    {
                        "first_touch_policy": "conversation_first",
                        "prospects": [
                            {
                                "profile_id": "p1",
                                "recommended_angle_id": "a1",
                                "evidence": [{"id": "e1", "type": "public_profile"}],
                                "angles": [
                                    {"angle_id": "a1", "family": "origin_story", "recommended": True, "message": "what made you start it?"},
                                    {"angle_id": "a2", "family": "recent_moment", "recommended": False, "message": "saw the new office\n\ndid it happen early?", "evidence_ids": ["e1"]},
                                    {"angle_id": "a3", "family": "craft_curiosity", "recommended": False, "message": "you write about service a lot\n\nwhat made that the focus?", "evidence_ids": ["e1"]},
                                ],
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            result = validate_messages(path)
            codes = {error["code"] for error in result["results"][0]["errors"]}
            self.assertFalse(result["valid"])
            self.assertIn("UNCITED_ANGLE", codes)

    def test_dossier_requires_provenance(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "dossier.json"
            path.write_text(
                json.dumps(
                    {
                        "dossiers": [
                            {
                                "profile_id": "p1",
                                "profile_url": "https://example.com/a",
                                "researched_at": "2026-08-26T00:00:00Z",
                                "facts": [{"id": "e1", "text": "fact", "confidence": "high"}],
                            }
                        ]
                    }
                ),
                encoding="utf-8",
            )
            result = validate_dossier(path)
            self.assertFalse(result["valid"])
            self.assertIn("fact 1 needs id, text, and url", result["results"][0]["errors"])

    def test_append_only_events_and_learning_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ledger = root / "outcomes.jsonl"
            for index in range(20):
                for event_name in ("sent", "replied", "positive_reply"):
                    event_file = root / "event.json"
                    event_file.write_text(
                        json.dumps(
                            {
                                "campaign_id": "c1",
                                "profile_id": f"p{index}",
                                "event": event_name,
                                "occurred_at": "2026-08-26T00:00:00Z",
                                "segment_id": "agency|pipeline|cold",
                                "angle_id": "trigger-v1",
                            }
                        ),
                        encoding="utf-8",
                    )
                    append_outcome(ledger, event_file)
            report = make_report(ledger, min_sends=20)
            self.assertEqual(report["event_count"], 60)
            self.assertEqual(report["groups"][0]["recommendation"], "scale_candidate")
            self.assertTrue(report["groups"][0]["requires_human_approval"])


if __name__ == "__main__":
    unittest.main()
