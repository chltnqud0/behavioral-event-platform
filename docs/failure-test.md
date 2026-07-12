# Failure Test Notes

This MVP includes small failure scenarios that map to real DMP operating concerns.

## Malformed Records

The event generator intentionally creates some invalid records:

- missing `session_id`
- unsafe backslash in `page_url`

Expected result:

- Ingestion rejects invalid records.
- Rejected records are written to `data/rejected/rejected.jsonl`.
- Valid records continue into the raw zone.

This demonstrates that one malformed event should not stop the whole pipeline.

## Duplicate Events

The generator appends one duplicate event.

Expected result:

- Cleansing removes duplicate `event_id` values.
- `data/processed/cleansing_summary.json` reports `duplicates_removed`.

This demonstrates idempotent batch processing behavior.

## Delivery Isolation

The segment batch writes delivery requests to `data/delivery_queue`.

Expected result:

- Segment calculation completes before delivery starts.
- Delivery worker writes results to `data/delivery_results`.
- In a future RabbitMQ version, retryable failures should remain retryable without blocking the DMP pipeline.

This demonstrates why audience activation should be decoupled from core processing.
