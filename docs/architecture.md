# Architecture

## Current Local Architecture

```text
Event Generator
  -> Ingestion Validator / API
  -> Raw Zone
  -> Cleansing Batch
  -> Processed Zone
  -> Segment Batch
  -> Delivery Queue
  -> Delivery Worker
```

## Why the First Version Is Local

This local version focuses on proving the data flow and operating story before introducing cloud cost or cluster complexity.

This keeps the project small enough to finish, while still making the later AWS and Kubernetes mapping obvious.

## Production Mapping

| Local MVP | AWS / Kubernetes Target |
| --- | --- |
| Event generator CLI | Synthetic load test client |
| Standard-library HTTP API | FastAPI/Spring Boot API on Kubernetes |
| Raw JSONL files | S3 raw zone |
| Cleansing CLI | Kubernetes CronJob or EMR/Hive batch |
| Processed JSONL files | S3 processed Parquet zone |
| Segment JSON files | Segment output table or DynamoDB |
| Delivery queue directory | RabbitMQ |
| Delivery worker CLI | Kubernetes worker Deployment |
| Docker Compose | Local bridge toward Kubernetes manifests |

## Privacy Boundary

The platform uses synthetic ADID-like identifiers only.

It does not collect:

- name
- phone number
- email
- resident registration number
- account number
- direct customer identifier

The intended privacy story is that marketing users can analyze behavior groups without identifying real people.
