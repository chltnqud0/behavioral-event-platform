from __future__ import annotations

import argparse
import json
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

from .ingest import raw_path_for
from .paths import (
    DELIVERY_RESULTS_DIR,
    AI_PROFILES_DIR,
    EVALUATION_DIR,
    PROCESSED_DIR,
    REJECTED_DIR,
    SEGMENTS_DIR,
    ensure_data_dirs,
)
from .schema import validate_event
from .profile_builder import find_profile, profile_context
from .storage import append_jsonl


def read_json_file(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def ingest_events(events: list[dict[str, Any]]) -> dict[str, int]:
    accepted = 0
    rejected = 0
    rejected_records: list[dict[str, Any]] = []

    for event in events:
        result = validate_event(event)
        if not result.ok:
            rejected += 1
            rejected_records.append({"reason": result.reason, "record": event})
            continue
        append_jsonl(raw_path_for(event), [event])
        accepted += 1

    if rejected_records:
        append_jsonl(REJECTED_DIR / "api_rejected.jsonl", rejected_records)

    return {"accepted": accepted, "rejected": rejected}


def platform_summary() -> dict[str, Any]:
    return {
        "ingest": read_json_file(REJECTED_DIR / "ingest_summary.json"),
        "cleansing": read_json_file(PROCESSED_DIR / "cleansing_summary.json"),
        "segments": read_json_file(SEGMENTS_DIR / "segment_summary.json"),
        "delivery": read_json_file(DELIVERY_RESULTS_DIR / "delivery_summary.json"),
        "ai_profiles": read_json_file(AI_PROFILES_DIR / "profile_summary.json"),
        "ai_evaluation": read_json_file(EVALUATION_DIR / "ai_context_evaluation.json"),
    }


class PlatformHandler(BaseHTTPRequestHandler):
    server_version = "BehaviorPlatformAPI/0.1"

    def do_GET(self) -> None:
        request = urlparse(self.path)
        if request.path == "/healthz":
            self.respond({"status": "ok"})
            return
        if request.path == "/summary":
            self.respond(platform_summary())
            return
        if request.path == "/ai-context":
            subject_id = parse_qs(request.query).get("adid", [""])[0]
            if not subject_id:
                self.respond({"error": "adid query parameter is required"}, HTTPStatus.BAD_REQUEST)
                return
            profile = find_profile(subject_id)
            if profile is None:
                self.respond({"error": "profile not found"}, HTTPStatus.NOT_FOUND)
                return
            self.respond(profile_context(profile))
            return
        self.respond({"error": "not found"}, HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        if self.path != "/events":
            self.respond({"error": "not found"}, HTTPStatus.NOT_FOUND)
            return

        content_length = int(self.headers.get("Content-Length", "0"))
        raw_body = self.rfile.read(content_length)
        try:
            payload = json.loads(raw_body.decode("utf-8"))
        except json.JSONDecodeError as exc:
            self.respond({"error": f"invalid JSON: {exc}"}, HTTPStatus.BAD_REQUEST)
            return

        events = payload if isinstance(payload, list) else [payload]
        if not all(isinstance(event, dict) for event in events):
            self.respond({"error": "payload must be an object or list of objects"}, HTTPStatus.BAD_REQUEST)
            return

        self.respond(ingest_events(events), HTTPStatus.ACCEPTED)

    def log_message(self, format: str, *args: Any) -> None:
        return

    def respond(self, payload: dict[str, Any], status: HTTPStatus = HTTPStatus.OK) -> None:
        body = json.dumps(payload, indent=2, sort_keys=True).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()

    ensure_data_dirs()
    server = ThreadingHTTPServer((args.host, args.port), PlatformHandler)
    print(f"behavior platform api listening on http://{args.host}:{args.port}")
    server.serve_forever()


if __name__ == "__main__":
    main()
