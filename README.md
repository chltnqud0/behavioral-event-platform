# Production-Ready Behavioral Event Platform

A local MVP of a behavioral data platform inspired by financial-sector DMP work, extended with a privacy-safe AI context layer.

The project uses synthetic web/app events only. It contains no company data, customer data, PII, or internal implementation details.

## What It Demonstrates

This project reproduces the core shape of a DMP-style behavioral data workflow:

```text
Synthetic web/app events
-> ingestion validation
-> raw JSONL zone
-> cleansing and deduplication batch
-> processed behavioral dataset
-> audience segmentation
-> evidence-backed anonymous profiles
-> AI-ready context and quality evaluation
-> async delivery request queue
-> mock ad-platform delivery worker
```

It is designed to show data engineering judgment:

- raw-before-processed data lake layout
- defensive parsing for malformed behavioral logs
- deduplication by `event_id`
- session-level event ordering
- marketing audience segmentation
- AI-ready behavioral profiles with confidence, evidence, and expiration
- allowlisted, PII-free context for downstream AI applications
- automated context quality checks for evidence, freshness, consistency, and leakage
- delivery isolation for external ad-platform activation
- API and Docker entry points for deployment readiness

## Skills Demonstrated

| Skill area | Evidence in this project |
| --- | --- |
| Data platform design | Raw and processed zones, replayable batch flow, production mapping to S3/Athena/RabbitMQ/Kubernetes |
| Data engineering | Event schema validation, malformed-record rejection, deduplication, session event ordering |
| DMP domain knowledge | Behavioral event types, audience segmentation, campaign landing users, high-intent audience logic |
| AI data engineering | Traceable derived features, context contracts, freshness controls, and offline quality evaluation |
| AI governance | PII-minimized context, explicit usage purpose, evidence lineage, and stale-feature detection |
| Reliability thinking | Failure notes, rerun-friendly raw storage, delivery isolation, API health check |
| DevOps readiness | Docker Compose, API entry point, testable CLI modules, Kubernetes-oriented architecture notes |

## Demo Output

The demo below was generated from an actual local run of the pipeline.

![End-to-end pipeline summary](docs/assets/pipeline-summary.png)

The run creates raw, processed, segment, delivery queue, and delivery result artifacts under `data/`.

![Generated data artifacts](docs/assets/data-artifacts.png)

## AI-Ready Context Layer

The project turns cleansed anonymous behavior into a bounded data contract for AI systems. It does not send raw event history or PII to an LLM.

```text
Processed behavioral events
-> Anonymous Profile Builder
-> derived interests with confidence, evidence, and expiration
-> allowlisted AI Context API
-> evidence, freshness, consistency, and PII-leakage evaluation
```

Example derived interest:

```json
{
  "product_id": "card_rewards",
  "score": 0.75,
  "confidence": 0.8,
  "evidence_event_ids": ["event-101", "event-133"],
  "updated_at": "2026-07-20T09:40:00Z",
  "expires_at": "2026-07-27T09:40:00Z",
  "source": "behavioral_events"
}
```

This intentionally uses structured retrieval instead of a vector database because the source data consists of exact behavioral facts and aggregates. An LLM can be attached later without changing the governed context contract.

## Quick Start

Run the full pipeline:

```powershell
$env:PYTHONPATH = "src"
python -m behavior_platform.demo --events 250
```

Expected result shape:

```text
ingest:   accepted events, rejected malformed events
cleanse:  processed events, duplicate events removed
segment:  audience segment files created
profile:  anonymous AI-ready profiles created
evaluate: evidence, freshness, consistency, and PII checks completed
delivery: delivery requests processed by worker
```

Verify the generated summaries:

```powershell
Get-Content -Raw data\rejected\ingest_summary.json
Get-Content -Raw data\processed\cleansing_summary.json
Get-Content -Raw data\segments\segment_summary.json
Get-Content -Raw data\ai_profiles\profile_summary.json
Get-Content -Raw data\evaluation\ai_context_evaluation.json
Get-Content -Raw data\delivery_results\delivery_summary.json
```

For a step-by-step walkthrough, see [docs/demo-scenario.md](docs/demo-scenario.md).

## API Mode

Run the ingestion API:

```powershell
$env:PYTHONPATH = "src"
python -m behavior_platform.api --host 127.0.0.1 --port 8080
```

Check health:

```powershell
curl.exe http://localhost:8080/healthz
```

See [docs/api.md](docs/api.md) for event ingestion examples.

After running the demo, request one generated AI context using an `adid` from `data\ai_profiles\profiles.jsonl`:

```powershell
curl.exe "http://localhost:8080/ai-context?adid=adid-0001"
```

## Docker Mode

Run the full demo in Docker:

```powershell
docker compose run --rm demo
```

Run the API in Docker:

```powershell
docker compose up api
```

See [docs/docker.md](docs/docker.md) for details.

## Event Schema

Required fields:

- `event_id`
- `adid`
- `session_id`
- `event_type`
- `channel`
- `page_url`
- `timestamp`
- `device_type`

Optional fields:

- `product_id`
- `campaign_id`
- `button_id`
- `scroll_depth`

Supported event types:

- `page_view`
- `scroll`
- `button_click`
- `product_view`
- `campaign_click`
- `application_submit`

## Audience Segments

The MVP creates three DMP-style segments:

| Segment | Meaning |
| --- | --- |
| `product_interest_7d` | Users who viewed a product page in the last 7 days |
| `high_intent_no_apply` | Users who viewed product pages at least 3 times but did not submit an application |
| `campaign_landing_users` | Users who entered through a campaign event |

These segments are intentionally close to real marketing activation use cases while using synthetic identifiers only.

## Production Mapping

| Local MVP | Production Equivalent |
| --- | --- |
| `python -m behavior_platform.api` | Ingestion API Deployment |
| `data/raw/.../events.jsonl` | S3 raw zone |
| `python -m behavior_platform.cleanse` | Kubernetes CronJob or EMR/Hive batch |
| `data/processed/events_processed.jsonl` | S3 processed Parquet zone |
| `data/segments/*.json` | Segment output table or serving store |
| `data/ai_profiles/profiles.jsonl` | DynamoDB or profile feature store |
| `GET /ai-context` | Governed customer context service for AI applications |
| `data/evaluation/*.json` | AI context quality metrics and monitoring checks |
| `data/delivery_queue/*.json` | RabbitMQ delivery queue |
| `python -m behavior_platform.delivery_worker` | Delivery worker Deployment |
| `docker-compose.yml` | Local bridge toward Kubernetes deployment |

## Design Decisions

Raw events are preserved before cleansing so failed or changed processing logic can be rerun from source records.

Invalid records are rejected without stopping the pipeline because behavioral logs can contain malformed values, missing fields, or unsafe escape characters.

Audience delivery is separated from segmentation because external ad APIs can be slow or unreliable. The local queue directory models the same decoupling that RabbitMQ would provide in a production version.

AI context is built from anonymous behavioral identifiers and an explicit field allowlist. Every inferred interest carries source event IDs and an expiration time, so downstream systems can distinguish observed behavior from derived, time-sensitive assumptions.

## Tests

```powershell
$env:PYTHONPATH = "src"
python -m unittest discover -s tests
```

## Documentation

- [Architecture](docs/architecture.md)
- [Demo scenario](docs/demo-scenario.md)
- [API](docs/api.md)
- [Docker](docs/docker.md)
- [Failure tests](docs/failure-test.md)
- [Runbook](docs/runbook.md)

## Portfolio Message

> Extended a DMP-style behavioral data pipeline with an AI-ready context layer that converts anonymous events into traceable, freshness-aware, and privacy-safe features for downstream AI applications.
