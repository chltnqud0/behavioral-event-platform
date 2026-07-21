# Architecture

## Current Local Architecture

```text
Event Generator
  -> Ingestion Validator / API
  -> Raw Zone
  -> Cleansing Batch
  -> Processed Zone
  -> Segment Batch
  -> Anonymous Profile Builder
  -> AI Context API / Quality Evaluation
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
| AI profile JSONL | DynamoDB or governed profile feature store |
| AI Context API | Internal context service consumed by approved AI applications |
| Context evaluation JSON | Data quality metrics, monitoring, and deployment gates |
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

## AI Context Boundary

The AI layer does not expose the full raw event history. The profile builder converts recent behavior into compact derived features and attaches:

- confidence score
- evidence event IDs
- update timestamp
- expiration timestamp
- source type

The Context API uses an explicit allowlist and declares `marketing_personalization` as its purpose. Structured event data remains in structured storage; a vector database would only be introduced later for genuinely unstructured sources such as policy documents or support conversations.
