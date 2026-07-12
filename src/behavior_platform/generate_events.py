from __future__ import annotations

import argparse
import random
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .paths import INPUT_DIR, ensure_data_dirs
from .storage import write_jsonl


PRODUCTS = ["loan_basic", "card_rewards", "insurance_plus", "savings_youth"]
CAMPAIGNS = ["summer_loan", "card_cashback", "insurance_family"]
DEVICES = ["ios", "android", "desktop_web", "mobile_web"]
EVENT_TYPES = [
    "page_view",
    "scroll",
    "button_click",
    "product_view",
    "campaign_click",
    "application_submit",
]


def build_event(now: datetime, index: int) -> dict[str, object]:
    event_type = random.choices(
        EVENT_TYPES,
        weights=[25, 15, 15, 25, 15, 5],
        k=1,
    )[0]
    product_id = random.choice(PRODUCTS)
    campaign_id = random.choice(CAMPAIGNS)
    adid = f"adid-{random.randint(1, 80):04d}"
    timestamp = now - timedelta(minutes=random.randint(0, 60 * 24 * 10))

    event = {
        "event_id": str(uuid.uuid4()),
        "adid": adid,
        "session_id": f"sess-{random.randint(1, 200):05d}",
        "event_type": event_type,
        "channel": random.choice(["web", "app"]),
        "page_url": f"/products/{product_id}",
        "timestamp": timestamp.isoformat().replace("+00:00", "Z"),
        "device_type": random.choice(DEVICES),
        "product_id": product_id,
    }

    if event_type == "campaign_click":
        event["campaign_id"] = campaign_id
        event["page_url"] = f"/campaigns/{campaign_id}"
    if event_type == "button_click":
        event["button_id"] = random.choice(["apply", "detail", "calculator"])
    if event_type == "scroll":
        event["scroll_depth"] = random.choice([25, 50, 75, 100])
    if event_type == "application_submit":
        event["button_id"] = "submit_application"

    if index % 97 == 0:
        event["page_url"] = "/broken\\path"
    if index % 131 == 0:
        event.pop("session_id", None)

    return event


def generate_events(count: int) -> list[dict[str, object]]:
    random.seed(42)
    now = datetime.now(timezone.utc)
    events = [build_event(now, index) for index in range(count)]
    if len(events) > 3:
        duplicate = dict(events[2])
        events.append(duplicate)
    return events


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=500)
    parser.add_argument("--output", type=Path, default=INPUT_DIR / "events.jsonl")
    args = parser.parse_args()

    ensure_data_dirs()
    events = generate_events(args.count)
    written = write_jsonl(args.output, events)
    print(f"generated={written} output={args.output}")


if __name__ == "__main__":
    main()
