import unittest

from behavior_platform.generate_events import generate_events
from behavior_platform.api import ingest_events
from behavior_platform.schema import validate_event
from behavior_platform.segment import calculate_segments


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


if __name__ == "__main__":
    unittest.main()
