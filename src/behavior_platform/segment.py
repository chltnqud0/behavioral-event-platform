from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone

from .paths import DELIVERY_QUEUE_DIR, PROCESSED_DIR, SEGMENTS_DIR, ensure_data_dirs
from .schema import parse_timestamp
from .storage import read_jsonl, write_json


def load_processed() -> list[dict[str, object]]:
    return list(read_jsonl(PROCESSED_DIR / "events_processed.jsonl"))


def calculate_segments(
    events: list[dict[str, object]], now: datetime | None = None
) -> dict[str, list[str]]:
    now = now or datetime.now(timezone.utc)
    seven_days_ago = now - timedelta(days=7)

    product_interest = {
        str(event["adid"])
        for event in events
        if event.get("event_type") == "product_view"
        and parse_timestamp(event["timestamp"]) >= seven_days_ago
    }

    product_views = Counter(
        str(event["adid"])
        for event in events
        if event.get("event_type") == "product_view"
    )
    submitted = {
        str(event["adid"])
        for event in events
        if event.get("event_type") == "application_submit"
    }
    high_intent_no_apply = {
        adid
        for adid, count in product_views.items()
        if count >= 3 and adid not in submitted
    }

    campaign_users = defaultdict(set)
    for event in events:
        if event.get("event_type") == "campaign_click":
            campaign_users[str(event.get("campaign_id", "unknown"))].add(str(event["adid"]))

    return {
        "product_interest_7d": sorted(product_interest),
        "high_intent_no_apply": sorted(high_intent_no_apply),
        "campaign_landing_users": sorted({adid for users in campaign_users.values() for adid in users}),
    }


def create_delivery_requests(segments: dict[str, list[str]]) -> int:
    created = 0
    for segment_name, adids in segments.items():
        payload = {
            "segment_name": segment_name,
            "destination": "mock_google_ads",
            "audience_size": len(adids),
            "adids": adids,
        }
        write_json(DELIVERY_QUEUE_DIR / f"{segment_name}.json", payload)
        created += 1
    return created


def segment() -> dict[str, int]:
    events = load_processed()
    segments = calculate_segments(events)
    for name, adids in segments.items():
        write_json(SEGMENTS_DIR / f"{name}.json", {"segment_name": name, "adids": adids, "size": len(adids)})
    requests = create_delivery_requests(segments)
    summary = {
        "processed_events": len(events),
        "segments_created": len(segments),
        "delivery_requests_created": requests,
    }
    write_json(SEGMENTS_DIR / "segment_summary.json", summary)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.parse_args()

    ensure_data_dirs()
    print(segment())


if __name__ == "__main__":
    main()
