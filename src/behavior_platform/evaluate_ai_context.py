from __future__ import annotations

import argparse
import json
from datetime import datetime
from typing import Any, Iterator

from .paths import AI_PROFILES_DIR, EVALUATION_DIR, PROCESSED_DIR, ensure_data_dirs
from .profile_builder import load_profiles, profile_context
from .schema import parse_timestamp
from .segment import calculate_segments
from .storage import read_jsonl, write_json


FORBIDDEN_PII_KEYS = {
    "name",
    "email",
    "phone",
    "address",
    "account_number",
    "card_number",
}


def _keys(value: Any) -> Iterator[str]:
    if isinstance(value, dict):
        for key, child in value.items():
            yield str(key).lower()
            yield from _keys(child)
    elif isinstance(value, list):
        for child in value:
            yield from _keys(child)


def evaluate_contexts(
    events: list[dict[str, Any]], profiles: list[dict[str, Any]]
) -> dict[str, int | float]:
    event_ids = {str(event["event_id"]) for event in events}
    interests = [interest for profile in profiles for interest in profile["derived_interests"]]
    evidence_total = sum(len(interest["evidence_event_ids"]) for interest in interests)
    valid_evidence = sum(
        evidence_id in event_ids
        for interest in interests
        for evidence_id in interest["evidence_event_ids"]
    )

    stale = 0
    for profile in profiles:
        as_of = parse_timestamp(profile["as_of"])
        stale += sum(parse_timestamp(interest["expires_at"]) < as_of for interest in profile["derived_interests"])

    expected_segments = calculate_segments(
        events,
        now=max((parse_timestamp(event["timestamp"]) for event in events), default=datetime.now().astimezone()),
    )
    expected_pairs = {
        (subject_id, segment_name)
        for segment_name, members in expected_segments.items()
        for subject_id in members
    }
    actual_pairs = {
        (str(profile["subject_id"]), segment_name)
        for profile in profiles
        for segment_name in profile["segment_memberships"]
    }
    segment_union = expected_pairs | actual_pairs
    segment_matches = len(segment_union - (expected_pairs ^ actual_pairs))

    contexts = [profile_context(profile) for profile in profiles]
    pii_leakage_count = sum(bool(set(_keys(context)) & FORBIDDEN_PII_KEYS) for context in contexts)
    context_sizes = [len(json.dumps(context, separators=(",", ":")).encode("utf-8")) for context in contexts]

    return {
        "profiles_evaluated": len(profiles),
        "evidence_coverage": round(valid_evidence / evidence_total, 4) if evidence_total else 1.0,
        "stale_interest_rate": round(stale / len(interests), 4) if interests else 0.0,
        "segment_consistency": round(segment_matches / len(segment_union), 4) if segment_union else 1.0,
        "pii_leakage_count": pii_leakage_count,
        "average_context_bytes": round(sum(context_sizes) / len(context_sizes), 2) if context_sizes else 0.0,
    }


def evaluate_profile_store() -> dict[str, int | float]:
    events = list(read_jsonl(PROCESSED_DIR / "events_processed.jsonl"))
    profiles = load_profiles()
    summary = evaluate_contexts(events, profiles)
    profile_summary_path = AI_PROFILES_DIR / "profile_summary.json"
    if profile_summary_path.exists():
        profile_summary = json.loads(profile_summary_path.read_text(encoding="utf-8"))
        summary["profile_build_latency_ms"] = profile_summary.get("build_latency_ms", 0.0)
    write_json(EVALUATION_DIR / "ai_context_evaluation.json", summary)
    return summary


def main() -> None:
    argparse.ArgumentParser().parse_args()
    ensure_data_dirs()
    print(evaluate_profile_store())


if __name__ == "__main__":
    main()
