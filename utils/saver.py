import csv
from datetime import datetime
from pathlib import Path
from loguru import logger


RESULTS_DIR = Path("results")


def save_to_csv(rows: list[dict], filename: str | None = None):
    if not rows:
        logger.warning("No data for save")
        return

    # ---------------- ensure folder ----------------
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    # ---------------- filename ----------------
    if filename is None:
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = f"result_{timestamp}.csv"

    file_path = RESULTS_DIR / filename

    # ---------------- write csv ----------------
    with open(file_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    logger.success(f"Saved to {file_path}")