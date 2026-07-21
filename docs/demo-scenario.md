# Demo Scenario

This scenario shows how to verify that the MVP actually ran end to end.

The story is:

> Synthetic behavioral events were generated, cleansed, segmented, converted into evidence-backed anonymous profiles, evaluated for AI-context quality, and delivered through an isolated worker flow.

## 1. Run the Full Pipeline

```powershell
$env:PYTHONPATH = "src"
python -m behavior_platform.demo --events 250
```

Expected example output:

```text
{
  'ingest': {'accepted': 247, 'rejected': 4, 'corrupt': 0},
  'cleanse': {'raw_files': 192, 'processed': 246, 'invalid_after_raw': 0, 'duplicates_removed': 1},
  'segment': {'processed_events': 246, 'segments_created': 3, 'delivery_requests_created': 3},
  'profile': {'processed_events': 246, 'profiles_created': 77, 'derived_interests_created': 60, 'build_latency_ms': 7.0},
  'ai_evaluation': {'profiles_evaluated': 77, 'evidence_coverage': 1.0, 'stale_interest_rate': 0.0, 'segment_consistency': 1.0, 'pii_leakage_count': 0},
  'delivery': {'delivered': 3, 'retryable_failure': 0}
}
```

The exact `raw_files` count can change if event timestamps change, but the flow should remain the same.

## 2. Confirm Ingestion Validation

```powershell
Get-Content -Raw data\rejected\ingest_summary.json
```

Expected meaning:

- `accepted`: valid events written to the raw zone
- `rejected`: invalid events rejected before raw storage
- `corrupt`: records that could not be parsed as JSON

Then inspect rejected records:

```powershell
Get-Content data\rejected\rejected.jsonl -TotalCount 5
```

What this proves:

The ingestion layer validates required fields and rejects malformed behavioral logs without stopping the whole pipeline.

## 3. Confirm Raw Zone Partitioning

```powershell
Get-ChildItem -Recurse data\raw | Select-Object -First 20 FullName
```

Expected path shape:

```text
data\raw\web\year=2026\month=07\day=11\hour=18\events.jsonl
data\raw\app\year=2026\month=07\day=11\hour=19\events.jsonl
```

What this proves:

Valid events are stored in an immutable raw zone separated by channel and event time, similar to an S3 raw data lake layout.

## 4. Confirm Cleansing and Deduplication

```powershell
Get-Content -Raw data\processed\cleansing_summary.json
```

Expected meaning:

- `processed`: records written to the processed dataset
- `duplicates_removed`: duplicate `event_id` values removed
- `invalid_after_raw`: invalid records found during cleansing

Then inspect processed events:

```powershell
Get-Content data\processed\events_processed.jsonl -TotalCount 3
```

What this proves:

The cleansing batch can rerun from raw data, remove duplicate events, and add session-level ordering fields.

## 5. Confirm Audience Segments

```powershell
Get-Content -Raw data\segments\segment_summary.json
Get-ChildItem data\segments
```

Expected segment files:

```text
campaign_landing_users.json
high_intent_no_apply.json
product_interest_7d.json
```

Example check:

```powershell
Get-Content -Raw data\segments\high_intent_no_apply.json
```

What this proves:

The platform turns raw behavior into marketing-ready audiences, which is the core DMP use case.

## 6. Confirm AI-Ready Profiles

```powershell
Get-Content -Raw data\ai_profiles\profile_summary.json
Get-Content data\ai_profiles\profiles.jsonl -TotalCount 1
```

What this proves:

Behavioral events are transformed into anonymous profiles whose inferred interests include confidence, source event IDs, update time, and expiration time.

## 7. Confirm AI Context Quality

```powershell
Get-Content -Raw data\evaluation\ai_context_evaluation.json
```

Expected quality signals:

- `evidence_coverage`: `1.0`
- `stale_interest_rate`: `0.0`
- `segment_consistency`: `1.0`
- `pii_leakage_count`: `0`

What this proves:

The project tests the data supplied to AI systems, not only the upstream pipeline. It checks lineage, freshness, consistency, payload size, and privacy boundaries.

## 8. Confirm Async Delivery

```powershell
Get-ChildItem data\delivery_queue
Get-Content -Raw data\delivery_results\delivery_summary.json
```

Expected meaning:

- segment batch creates delivery requests
- delivery worker processes those requests separately
- core segmentation is not coupled to external ad-platform delivery

What this proves:

Audience activation is isolated from core data processing, matching the reason to use RabbitMQ or a similar queue in a production design.

## 9. Interview Explanation

Use this short explanation:

> I built a local MVP based on my DMP experience and extended it with an AI-ready context layer. The platform converts anonymous behavioral events into marketing segments and traceable derived interests. Each inferred feature includes confidence, evidence, and expiration, while an automated evaluation checks freshness, consistency, and PII leakage before the context is exposed to downstream AI applications.

Use this technical explanation:

> The raw zone is intentionally preserved before cleansing so failed batch logic can be rerun. The cleansing step removes invalid and duplicate records and adds session event ordering. Segment outputs represent marketing audiences such as product interest, high intent without application, and campaign landing users. Delivery requests are written separately to model RabbitMQ-style decoupling from external ad-platform APIs.

## 10. What To Show On Screen

Recommended order:

1. Run `python -m behavior_platform.demo --events 250`.
2. Open `data\rejected\ingest_summary.json`.
3. Open `data\processed\cleansing_summary.json`.
4. Open `data\segments\high_intent_no_apply.json`.
5. Open `data\delivery_results\delivery_summary.json`.
6. Open `data\ai_profiles\profiles.jsonl` and point to evidence and expiration fields.
7. Open `data\evaluation\ai_context_evaluation.json` and explain the quality gates.
8. Explain how each local file maps to S3, a profile store, an internal AI Context API, and RabbitMQ delivery.

## 11. Regenerate README Screenshots

After running the demo, regenerate README screenshots from the actual output files:

```powershell
$env:PYTHONPATH = "src"
python scripts\render_readme_screenshots.py
```

The images are written to `docs\assets`.
