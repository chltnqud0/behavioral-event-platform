# Runbook

## Run Full Demo

```powershell
$env:PYTHONPATH = "src"
python -m behavior_platform.demo --events 500
```

## Check Output

Expected directories:

- `data/input`
- `data/raw`
- `data/rejected`
- `data/processed`
- `data/segments`
- `data/delivery_queue`
- `data/delivery_results`

## Common Failure Scenarios

### Malformed Event

Symptom:

- Records appear in `data/rejected/rejected.jsonl`.

Action:

1. Open rejected records.
2. Check `reason`.
3. Fix upstream schema or cleansing logic.
4. Rerun ingestion and cleansing.

### Duplicate Event

Symptom:

- Cleansing summary reports `duplicates_removed > 0`.

Action:

1. Confirm duplicate `event_id`.
2. Verify one canonical event remains in processed output.
3. Rerun segment batch.

### Delivery Failure

Symptom:

- Delivery result has `status: retryable_failure`.

Action:

1. Keep the request in the queue for retry in the next worker run.
2. Check external platform API status.
3. Move repeatedly failing requests to a dead-letter queue in the RabbitMQ version.
