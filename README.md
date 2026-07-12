# Production-Ready Behavioral Event Platform

A local MVP of a behavioral data platform inspired by financial-sector DMP work.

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
-> async delivery request queue
-> mock ad-platform delivery worker
```

It is designed to show data engineering judgment:

- raw-before-processed data lake layout
- defensive parsing for malformed behavioral logs
- deduplication by `event_id`
- session-level event ordering
- marketing audience segmentation
- delivery isolation for external ad-platform activation
- API and Docker entry points for deployment readiness

## Skills Demonstrated

| Skill area | Evidence in this project |
| --- | --- |
| Data platform design | Raw and processed zones, replayable batch flow, production mapping to S3/Athena/RabbitMQ/Kubernetes |
| Data engineering | Event schema validation, malformed-record rejection, deduplication, session event ordering |
| DMP domain knowledge | Behavioral event types, audience segmentation, campaign landing users, high-intent audience logic |
| Reliability thinking | Failure notes, rerun-friendly raw storage, delivery isolation, API health check |
| DevOps readiness | Docker Compose, API entry point, testable CLI modules, Kubernetes-oriented architecture notes |

## Demo Output

The demo below was generated from an actual local run of the pipeline.

![End-to-end pipeline summary](docs/assets/pipeline-summary.png)

The run creates raw, processed, segment, delivery queue, and delivery result artifacts under `data/`.

![Generated data artifacts](docs/assets/data-artifacts.png)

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
delivery: delivery requests processed by worker
```

Verify the generated summaries:

```powershell
Get-Content -Raw data\rejected\ingest_summary.json
Get-Content -Raw data\processed\cleansing_summary.json
Get-Content -Raw data\segments\segment_summary.json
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
| `data/delivery_queue/*.json` | RabbitMQ delivery queue |
| `python -m behavior_platform.delivery_worker` | Delivery worker Deployment |
| `docker-compose.yml` | Local bridge toward Kubernetes deployment |

## Design Decisions

Raw events are preserved before cleansing so failed or changed processing logic can be rerun from source records.

Invalid records are rejected without stopping the pipeline because behavioral logs can contain malformed values, missing fields, or unsafe escape characters.

Audience delivery is separated from segmentation because external ad APIs can be slow or unreliable. The local queue directory models the same decoupling that RabbitMQ would provide in a production version.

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

> A synthetic behavioral event platform that reproduces the core shape of a financial-sector DMP workflow: event collection, raw storage, defensive cleansing, audience segmentation, and asynchronous audience delivery.
