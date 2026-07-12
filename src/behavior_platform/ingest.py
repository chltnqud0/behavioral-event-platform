from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path

from .paths import INPUT_DIR, RAW_DIR, REJECTED_DIR, ensure_data_dirs
from .schema import parse_timestamp, validate_event
from .storage import append_jsonl, read_jsonl, write_json


def raw_path_for(event: dict[str, object]) -> Path:
    timestamp = parse_timestamp(event["timestamp"])
    channel = str(event["channel"])
    return (
        RAW_DIR
        / channel
        / f"year={timestamp.year:04d}"
        / f"month={timestamp.month:02d}"
        / f"day={timestamp.day:02d}"
        / f"hour={timestamp.hour:02d}"
        / "events.jsonl"
    )


def ingest_file(input_path: Path) -> dict[str, int]:
    accepted = 0
    rejected = 0
    corrupt = 0
    rejected_records: list[dict[str, object]] = []

    for event in read_jsonl(input_path):
        if event.get("_corrupt"):
            corrupt += 1
            rejected += 1
            rejected_records.append({"reason": event["_error"], "record": event})
            continue

        result = validate_event(event)
        if not result.ok:
            rejected += 1
            rejected_records.append({"reason": result.reason, "record": event})
            continue

        append_jsonl(raw_path_for(event), [event])
        accepted += 1

    if rejected_records:
        append_jsonl(REJECTED_DIR / "rejected.jsonl", rejected_records)

    summary = {"accepted": accepted, "rejected": rejected, "corrupt": corrupt}
    write_json(REJECTED_DIR / "ingest_summary.json", summary)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=INPUT_DIR / "events.jsonl")
    args = parser.parse_args()

    ensure_data_dirs()
    started_at = datetime.now(timezone.utc)
    summary = ingest_file(args.input)
    elapsed = (datetime.now(timezone.utc) - started_at).total_seconds()
    print({**summary, "elapsed_seconds": round(elapsed, 3)})


if __name__ == "__main__":
    main()
