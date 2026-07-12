from __future__ import annotations

import argparse
from collections import defaultdict

from .paths import PROCESSED_DIR, RAW_DIR, ensure_data_dirs
from .schema import parse_timestamp, validate_event
from .storage import read_jsonl, write_json, write_jsonl


def raw_files() -> list:
    return sorted(RAW_DIR.glob("**/*.jsonl"))


def cleanse() -> dict[str, int]:
    seen_event_ids: set[str] = set()
    processed: list[dict[str, object]] = []
    invalid_after_raw = 0
    duplicates_removed = 0

    for path in raw_files():
        for event in read_jsonl(path):
            result = validate_event(event)
            if event.get("_corrupt") or not result.ok:
                invalid_after_raw += 1
                continue

            event_id = str(event["event_id"])
            if event_id in seen_event_ids:
                duplicates_removed += 1
                continue

            seen_event_ids.add(event_id)
            event["event_date"] = parse_timestamp(event["timestamp"]).date().isoformat()
            processed.append(event)

    processed.sort(key=lambda item: (str(item["adid"]), str(item["session_id"]), str(item["timestamp"])))

    sessions: dict[str, list[dict[str, object]]] = defaultdict(list)
    for event in processed:
        sessions[str(event["session_id"])].append(event)

    for session_events in sessions.values():
        for sequence, event in enumerate(session_events, start=1):
            event["session_event_sequence"] = sequence

    written = write_jsonl(PROCESSED_DIR / "events_processed.jsonl", processed)
    summary = {
        "raw_files": len(raw_files()),
        "processed": written,
        "invalid_after_raw": invalid_after_raw,
        "duplicates_removed": duplicates_removed,
    }
    write_json(PROCESSED_DIR / "cleansing_summary.json", summary)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.parse_args()

    ensure_data_dirs()
    print(cleanse())


if __name__ == "__main__":
    main()
