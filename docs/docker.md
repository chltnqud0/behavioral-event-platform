# Docker

Docker support is intentionally small in this version.

It proves the project can run outside a local Python setup and prepares the next Kubernetes iteration.

## Run The Demo

```powershell
docker compose run --rm demo
```

The container writes output to the local `data/` directory through a bind mount.

## Run The API

```powershell
docker compose up api
```

Then check:

```powershell
curl.exe http://localhost:8080/healthz
curl.exe http://localhost:8080/summary
```

## Why This Matters

The Docker setup is the bridge between the local MVP and a later Kubernetes version:

- the `demo` service maps to batch jobs or CronJobs
- the `api` service maps to an ingestion Deployment
- the mounted `data/` directory maps to object storage such as S3
