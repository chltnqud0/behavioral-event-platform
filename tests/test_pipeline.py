import unittest

from behavior_platform.generate_events import generate_events
from behavior_platform.api import ingest_events
from behavior_platform.schema import validate_event
from behavior_platform.segment import calculate_segments
from behavior_platform.profile_builder import build_profiles, profile_context
from behavior_platform.evaluate_ai_context import evaluate_contexts
from datetime import datetime, timezone


class PipelineTests(unittest.TestCase):
    def test_generator_creates_some_valid_events(self):
        events = generate_events(20)
        valid = [event for event in events if validate_event(event).ok]
        self.assertTrue(valid)

    def test_high_intent_segment_excludes_submitters(self):
        events = [
            {
                "event_id": "1",
                "adid": "adid-0001",
                "session_id": "s1",
                "event_type": "product_view",
                "channel": "web",
                "page_url": "/products/card",
                "timestamp": "2026-07-11T00:00:00Z",
                "device_type": "desktop_web",
            },
            {
                "event_id": "2",
                "adid": "adid-0001",
                "session_id": "s1",
                "event_type": "product_view",
                "channel": "web",
                "page_url": "/products/card",
                "timestamp": "2026-07-11T00:01:00Z",
                "device_type": "desktop_web",
            },
            {
                "event_id": "3",
                "adid": "adid-0001",
                "session_id": "s1",
                "event_type": "product_view",
                "channel": "web",
                "page_url": "/products/card",
                "timestamp": "2026-07-11T00:02:00Z",
                "device_type": "desktop_web",
            },
            {
                "event_id": "4",
                "adid": "adid-0002",
                "session_id": "s2",
                "event_type": "product_view",
                "channel": "app",
                "page_url": "/products/loan",
                "timestamp": "2026-07-11T00:03:00Z",
                "device_type": "ios",
            },
            {
                "event_id": "5",
                "adid": "adid-0002",
                "session_id": "s2",
                "event_type": "application_submit",
                "channel": "app",
                "page_url": "/products/loan/apply",
                "timestamp": "2026-07-11T00:04:00Z",
                "device_type": "ios",
            },
        ]

        segments = calculate_segments(events)
        self.assertIn("adid-0001", segments["high_intent_no_apply"])
        self.assertNotIn("adid-0002", segments["high_intent_no_apply"])

    def test_api_ingest_rejects_invalid_event(self):
        result = ingest_events(
            [
                {
                    "event_id": "bad-1",
                    "adid": "adid-0001",
                    "event_type": "page_view",
                    "channel": "web",
                    "page_url": "/products/card",
                    "timestamp": "2026-07-11T00:00:00Z",
                    "device_type": "desktop_web",
                }
            ]
        )
        self.assertEqual({"accepted": 0, "rejected": 1}, result)

    def test_profile_preserves_evidence_and_excludes_pii(self):
        events = [
            {
                "event_id": "profile-1",
                "adid": "adid-ai-0001",
                "session_id": "session-ai-1",
                "event_type": "product_view",
                "channel": "web",
                "page_url": "/products/card_rewards",
                "timestamp": "2026-07-20T10:00:00Z",
                "device_type": "desktop_web",
                "product_id": "card_rewards",
            }
        ]
        as_of = datetime(2026, 7, 20, 10, 0, tzinfo=timezone.utc)

        profile = build_profiles(events, as_of=as_of)[0]
        context = profile_context(profile)

        self.assertEqual(["profile-1"], context["derived_interests"][0]["evidence_event_ids"])
        self.assertNotIn("email", context)
        self.assertEqual("marketing_personalization", context["purpose"])

    def test_ai_context_evaluation_detects_clean_context(self):
        events = generate_events(20)
        valid_events = [event for event in events if validate_event(event).ok]
        profiles = build_profiles(valid_events)

        evaluation = evaluate_contexts(valid_events, profiles)

        self.assertEqual(1.0, evaluation["evidence_coverage"])
        self.assertEqual(0, evaluation["pii_leakage_count"])
        self.assertEqual(1.0, evaluation["segment_consistency"])


if __name__ == "__main__":
    unittest.main()
