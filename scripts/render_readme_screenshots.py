from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "docs" / "assets"
DATA = ROOT / "data"


def load_json(path: Path) -> dict:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = [
        "C:/Windows/Fonts/consolab.ttf" if bold else "C:/Windows/Fonts/consola.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for candidate in candidates:
        path = Path(candidate)
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def draw_terminal(path: Path, title: str, lines: list[str]) -> None:
    width = 1180
    line_height = 32
    height = 120 + (len(lines) * line_height)
    image = Image.new("RGB", (width, height), "#111827")
    draw = ImageDraw.Draw(image)

    draw.rounded_rectangle((24, 24, width - 24, height - 24), radius=18, fill="#0b1220", outline="#334155", width=2)
    draw.ellipse((48, 50, 64, 66), fill="#ef4444")
    draw.ellipse((74, 50, 90, 66), fill="#f59e0b")
    draw.ellipse((100, 50, 116, 66), fill="#22c55e")
    draw.text((144, 46), title, fill="#e5e7eb", font=font(22, bold=True))

    y = 94
    mono = font(22)
    for line in lines:
        color = "#a7f3d0" if line.strip().startswith(("accepted", "processed", "segments", "profiles", "evidence", "segment_consistency", "delivered")) else "#dbeafe"
        if line.strip().startswith(("rejected", "duplicates_removed")):
            color = "#fde68a"
        draw.text((56, y), line, fill=color, font=mono)
        y += line_height

    image.save(path)


def draw_pipeline_summary(path: Path) -> None:
    ingest = load_json(DATA / "rejected" / "ingest_summary.json")
    cleansing = load_json(DATA / "processed" / "cleansing_summary.json")
    segments = load_json(DATA / "segments" / "segment_summary.json")
    delivery = load_json(DATA / "delivery_results" / "delivery_summary.json")
    profiles = load_json(DATA / "ai_profiles" / "profile_summary.json")
    evaluation = load_json(DATA / "evaluation" / "ai_context_evaluation.json")

    lines = [
        "$ python -m behavior_platform.demo --events 250",
        "",
        f"accepted             {ingest.get('accepted', 0)}",
        f"rejected             {ingest.get('rejected', 0)}",
        f"processed            {cleansing.get('processed', 0)}",
        f"duplicates_removed   {cleansing.get('duplicates_removed', 0)}",
        f"segments_created     {segments.get('segments_created', 0)}",
        f"profiles_created     {profiles.get('profiles_created', 0)}",
        f"evidence_coverage    {evaluation.get('evidence_coverage', 0):.1%}",
        f"segment_consistency  {evaluation.get('segment_consistency', 0):.1%}",
        f"pii_leakage_count    {evaluation.get('pii_leakage_count', 0)}",
        f"delivery_requests    {segments.get('delivery_requests_created', 0)}",
        f"delivered            {delivery.get('delivered', 0)}",
    ]
    draw_terminal(path, "End-to-End Pipeline Run", lines)


def draw_artifacts(path: Path) -> None:
    segment_files = sorted(p.name for p in (DATA / "segments").glob("*.json") if p.name != "segment_summary.json")
    raw_examples = sorted(str(p.relative_to(ROOT)) for p in (DATA / "raw").glob("**/events.jsonl"))[:4]
    lines = [
        "$ Get-ChildItem data",
        "",
        "raw zone examples",
        *raw_examples,
        "",
        "segment outputs",
        *segment_files,
        "",
        "ai_profiles/profiles.jsonl",
        "evaluation/ai_context_evaluation.json",
        "",
        "delivery_results/delivery_summary.json",
    ]
    draw_terminal(path, "Generated Data Artifacts", lines)


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    draw_pipeline_summary(ASSETS / "pipeline-summary.png")
    draw_artifacts(ASSETS / "data-artifacts.png")
    print(f"rendered screenshots in {ASSETS}")


if __name__ == "__main__":
    main()
