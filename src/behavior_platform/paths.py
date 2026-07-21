from pathlib import Path
import shutil


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
INPUT_DIR = DATA_DIR / "input"
RAW_DIR = DATA_DIR / "raw"
REJECTED_DIR = DATA_DIR / "rejected"
PROCESSED_DIR = DATA_DIR / "processed"
SEGMENTS_DIR = DATA_DIR / "segments"
DELIVERY_QUEUE_DIR = DATA_DIR / "delivery_queue"
DELIVERY_RESULTS_DIR = DATA_DIR / "delivery_results"
AI_PROFILES_DIR = DATA_DIR / "ai_profiles"
EVALUATION_DIR = DATA_DIR / "evaluation"


def ensure_data_dirs() -> None:
    for path in [
        INPUT_DIR,
        RAW_DIR,
        REJECTED_DIR,
        PROCESSED_DIR,
        SEGMENTS_DIR,
        DELIVERY_QUEUE_DIR,
        DELIVERY_RESULTS_DIR,
        AI_PROFILES_DIR,
        EVALUATION_DIR,
    ]:
        path.mkdir(parents=True, exist_ok=True)


def reset_data_dirs() -> None:
    project_root = PROJECT_ROOT.resolve()
    data_dir = DATA_DIR.resolve()
    if project_root not in data_dir.parents:
        raise RuntimeError(f"refusing to reset data outside project root: {data_dir}")
    if DATA_DIR.exists():
        shutil.rmtree(DATA_DIR)
    ensure_data_dirs()
