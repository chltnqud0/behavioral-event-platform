FROM python:3.12-slim

WORKDIR /app

ENV PYTHONPATH=/app/src

COPY pyproject.toml README.md ./
COPY src ./src
COPY docs ./docs

CMD ["python", "-m", "behavior_platform.demo", "--events", "500"]
