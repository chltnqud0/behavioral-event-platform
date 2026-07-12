from __future__ import annotations

import argparse
import hashlib
from datetime import datetime, timezone

from .paths import DELIVERY_QUEUE_DIR, DELIVERY_RESULTS_DIR, ensure_data_dirs
from .storage import write_json
import json


def should_fail(segment_name: str) -> bool:
    digest = hashlib.sha256(segment_name.encode("utf-8")).hexdigest()
    return int(digest[-1], 16) % 11 == 0


def process_delivery_requests() -> dict[str, int]:
    delivered = 0
    retryable_failure = 0

    for path in sorted(DELIVERY_QUEUE_DIR.glob("*.json")):
        payload = json.loads(path.read_text(encoding="utf-8"))
        status = "retryable_failure" if should_fail(str(payload["segment_name"])) else "delivered"
        result = {
            "segment_name": payload["segment_name"],
            "destination": payload["destination"],
            "audience_size": payload["audience_size"],
            "status": status,
            "processed_at": datetime.now(timezone.utc).isoformat(),
        }
        write_json(DELIVERY_RESULTS_DIR / path.name, result)
        if status == "delivered":
            delivered += 1
        else:
            retryable_failure += 1

    summary = {"delivered": delivered, "retryable_failure": retryable_failure}
    write_json(DELIVERY_RESULTS_DIR / "delivery_summary.json", summary)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.parse_args()

    ensure_data_dirs()
    print(process_delivery_requests())


if __name__ == "__main__":
    main()
