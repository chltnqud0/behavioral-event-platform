from __future__ import annotations

import argparse

from .cleanse import cleanse
from .delivery_worker import process_delivery_requests
from .generate_events import generate_events
from .ingest import ingest_file
from .paths import INPUT_DIR, reset_data_dirs
from .profile_builder import build_profile_store
from .segment import segment
from .storage import write_jsonl
from .evaluate_ai_context import evaluate_profile_store


def run_demo(events: int) -> dict[str, dict[str, int]]:
    reset_data_dirs()
    input_path = INPUT_DIR / "events.jsonl"
    write_jsonl(input_path, generate_events(events))
    return {
        "ingest": ingest_file(input_path),
        "cleanse": cleanse(),
        "segment": segment(),
        "profile": build_profile_store(),
        "ai_evaluation": evaluate_profile_store(),
        "delivery": process_delivery_requests(),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--events", type=int, default=500)
    args = parser.parse_args()
    print(run_demo(args.events))


if __name__ == "__main__":
    main()
