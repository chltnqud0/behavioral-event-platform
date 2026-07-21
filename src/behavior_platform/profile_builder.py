from __future__ import annotations

import argparse
import time
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from typing import Any

from .paths import AI_PROFILES_DIR, PROCESSED_DIR, ensure_data_dirs
from .schema import parse_timestamp
from .segment import calculate_segments
from .storage import read_jsonl, write_json, write_jsonl


INTEREST_EVENT_WEIGHTS = {
    "product_view": 0.25,
    "button_click": 0.15,
    "application_submit": 0.5,
}
PROFILE_WINDOW_DAYS = 7
MAX_EVIDENCE_EVENTS = 5


def _iso(value: datetime) -> str:
    return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def build_profiles(
    events: list[dict[str, Any]], as_of: datetime | None = None
) -> list[dict[str, Any]]:
    if not events:
        return []

    event_times = [parse_timestamp(event["timestamp"]) for event in events]
    effective_as_of = as_of or max(event_times)
    cutoff = effective_as_of - timedelta(days=PROFILE_WINDOW_DAYS)
    segments = calculate_segments(events, now=effective_as_of)
    segment_memberships: dict[str, list[str]] = defaultdict(list)
    for segment_name, members in segments.items():
        for adid in members:
            segment_memberships[adid].append(segment_name)

    all_events_by_subject: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for event in events:
        all_events_by_subject[str(event["adid"])].append(event)

    profiles: list[dict[str, Any]] = []
    for adid, all_subject_events in sorted(all_events_by_subject.items()):
        subject_events = [
            event
            for event in all_subject_events
            if parse_timestamp(event["timestamp"]) >= cutoff
        ]
        subject_events.sort(key=lambda event: parse_timestamp(event["timestamp"]), reverse=True)
        event_counts = Counter(str(event["event_type"]) for event in subject_events)
        product_events: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for event in subject_events:
            product_id = event.get("product_id")
            if product_id and event.get("event_type") in INTEREST_EVENT_WEIGHTS:
                product_events[str(product_id)].append(event)

        interests = []
        for product_id, evidence in product_events.items():
            score = min(
                1.0,
                sum(INTEREST_EVENT_WEIGHTS[str(event["event_type"])] for event in evidence),
            )
            latest = max(parse_timestamp(event["timestamp"]) for event in evidence)
            evidence_ids = [str(event["event_id"]) for event in evidence[:MAX_EVIDENCE_EVENTS]]
            interests.append(
                {
                    "product_id": product_id,
                    "score": round(score, 2),
                    "confidence": round(min(0.99, 0.5 + (0.1 * len(evidence))), 2),
                    "evidence_event_ids": evidence_ids,
                    "updated_at": _iso(latest),
                    "expires_at": _iso(latest + timedelta(days=PROFILE_WINDOW_DAYS)),
                    "source": "behavioral_events",
                }
            )
        interests.sort(key=lambda item: (-item["score"], item["product_id"]))

        profiles.append(
            {
                "subject_id": adid,
                "profile_type": "anonymous_behavioral_profile",
                "as_of": _iso(effective_as_of),
                "window_days": PROFILE_WINDOW_DAYS,
                "observed_behavior": {
                    "event_count": len(subject_events),
                    "event_type_counts": dict(sorted(event_counts.items())),
                    "latest_event_at": str(subject_events[0]["timestamp"]) if subject_events else None,
                },
                "derived_interests": interests,
                "segment_memberships": sorted(segment_memberships.get(adid, [])),
            }
        )
    return profiles


def profile_context(profile: dict[str, Any]) -> dict[str, Any]:
    """Return the explicit, PII-free contract exposed to downstream AI systems."""
    return {
        "subject_id": profile["subject_id"],
        "purpose": "marketing_personalization",
        "profile_type": profile["profile_type"],
        "as_of": profile["as_of"],
        "window_days": profile["window_days"],
        "observed_behavior": profile["observed_behavior"],
        "derived_interests": profile["derived_interests"],
        "segment_memberships": profile["segment_memberships"],
    }


def load_profiles() -> list[dict[str, Any]]:
    return list(read_jsonl(AI_PROFILES_DIR / "profiles.jsonl"))


def find_profile(subject_id: str) -> dict[str, Any] | None:
    return next(
        (profile for profile in load_profiles() if profile.get("subject_id") == subject_id),
        None,
    )


def build_profile_store() -> dict[str, int | float]:
    started = time.perf_counter()
    events = list(read_jsonl(PROCESSED_DIR / "events_processed.jsonl"))
    profiles = build_profiles(events)
    write_jsonl(AI_PROFILES_DIR / "profiles.jsonl", profiles)
    summary: dict[str, int | float] = {
        "processed_events": len(events),
        "profiles_created": len(profiles),
        "derived_interests_created": sum(len(profile["derived_interests"]) for profile in profiles),
        "build_latency_ms": round((time.perf_counter() - started) * 1000, 2),
    }
    write_json(AI_PROFILES_DIR / "profile_summary.json", summary)
    return summary


def main() -> None:
    argparse.ArgumentParser().parse_args()
    ensure_data_dirs()
    print(build_profile_store())


if __name__ == "__main__":
    main()
