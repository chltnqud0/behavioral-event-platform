from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any


VALID_EVENT_TYPES = {
    "page_view",
    "scroll",
    "button_click",
    "product_view",
    "campaign_click",
    "application_submit",
}

VALID_CHANNELS = {"web", "app"}

REQUIRED_FIELDS = {
    "event_id",
    "adid",
    "session_id",
    "event_type",
    "channel",
    "page_url",
    "timestamp",
    "device_type",
}


@dataclass(frozen=True)
class ValidationResult:
    ok: bool
    reason: str = ""


def parse_timestamp(value: Any) -> datetime:
    if not isinstance(value, str):
        raise ValueError("timestamp must be a string")
    normalized = value.replace("Z", "+00:00")
    parsed = datetime.fromisoformat(normalized)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def validate_event(event: dict[str, Any]) -> ValidationResult:
    missing = sorted(field for field in REQUIRED_FIELDS if not event.get(field))
    if missing:
        return ValidationResult(False, f"missing required fields: {', '.join(missing)}")

    if event["event_type"] not in VALID_EVENT_TYPES:
        return ValidationResult(False, f"invalid event_type: {event['event_type']}")

    if event["channel"] not in VALID_CHANNELS:
        return ValidationResult(False, f"invalid channel: {event['channel']}")

    try:
        parse_timestamp(event["timestamp"])
    except (TypeError, ValueError) as exc:
        return ValidationResult(False, f"invalid timestamp: {exc}")

    if "\\" in str(event.get("page_url", "")):
        return ValidationResult(False, "page_url contains unsafe escape character")

    return ValidationResult(True)

