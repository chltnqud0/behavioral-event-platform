# API

The MVP includes a small standard-library HTTP API to show how ingestion can be exposed as a service before moving to FastAPI or Spring Boot.

## Run Locally

```powershell
$env:PYTHONPATH = "src"
python -m behavior_platform.api --host 127.0.0.1 --port 8080
```

## Health Check

```powershell
curl.exe http://localhost:8080/healthz
```

Expected response:

```json
{
  "status": "ok"
}
```

## Ingest One Event

```powershell
curl.exe -X POST http://localhost:8080/events -H "Content-Type: application/json" -d "{\"event_id\":\"manual-001\",\"adid\":\"adid-demo\",\"session_id\":\"sess-demo\",\"event_type\":\"page_view\",\"channel\":\"web\",\"page_url\":\"/products/card_rewards\",\"timestamp\":\"2026-07-11T00:00:00Z\",\"device_type\":\"desktop_web\"}"
```

Expected response:

```json
{
  "accepted": 1,
  "rejected": 0
}
```

## Summary

```powershell
curl.exe http://localhost:8080/summary
```

This returns the latest pipeline summaries from `data/`.

## AI Context

Run the full demo first so the profile store exists, then select an identifier:

```powershell
Get-Content data\ai_profiles\profiles.jsonl -TotalCount 1
curl.exe "http://localhost:8080/ai-context?adid=adid-0001"
```

The endpoint returns only the approved AI context contract:

- anonymous subject identifier
- recent behavioral aggregates
- derived interests with evidence and expiration
- DMP segment memberships
- profile freshness
- declared usage purpose

It returns `400` when `adid` is missing and `404` when no profile exists. Raw logs and direct personal identifiers are never included.
