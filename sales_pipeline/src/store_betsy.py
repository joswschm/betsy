from pathlib import Path
import json
from datetime import date
from typing import List, Dict, Any


def append_betsy_month(
    period: str,
    commission_total: float,
    line_items: List[str],
    output_dir: Path = Path("data/processed/betsy")
) -> None:
    """
    Append Betsy Lindell monthly commission data to a cumulative JSON file.

    Guarantees:
    - One record per period
    - Stable schema using `period`
    - Safe against missing / legacy keys
    """

    output_dir.mkdir(parents=True, exist_ok=True)
    store_path = output_dir / "betsy_history.json"

    # -----------------------------
    # Load existing history safely
    # -----------------------------
    if store_path.exists():
        with open(store_path, "r") as f:
            history: List[Dict[str, Any]] = json.load(f)
    else:
        history = []

    # -----------------------------
    # Prevent duplicate periods
    # -----------------------------
    for entry in history:
        if entry.get("period") == period:
            raise ValueError(
                f"❌ Period '{period}' already exists in betsy_history.json"
            )

    # -----------------------------
    # Create new record
    # -----------------------------
    record = {
        "period": period,
        "commission_total": float(commission_total),
        "line_items": list(line_items),
        "ingested_on": date.today().isoformat(),
    }

    history.append(record)

    # -----------------------------
    # Persist to disk
    # -----------------------------
    with open(store_path, "w") as f:
        json.dump(history, f, indent=2)

    print(f"✅ Stored Betsy data for {period}")
