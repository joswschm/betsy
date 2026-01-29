from pathlib import Path
from datetime import datetime
import pandas as pd

FACT_DIR = Path("data/fact")

def persist_fact_table(df: pd.DataFrame, source_name: str) -> Path:
    """
    Persist the full cleaned line-item dataset as an immutable fact-table snapshot.
    Ensures Parquet-compatible dtypes.
    """

    FACT_DIR.mkdir(parents=True, exist_ok=True)

    # --- FIX: ensure object columns are strings ---
    df_to_save = df.copy()
    for col in df_to_save.columns:
        if df_to_save[col].dtype == "object":
            df_to_save[col] = df_to_save[col].astype(str)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{source_name}_{timestamp}.parquet"
    path = FACT_DIR / filename

    df_to_save.to_parquet(path, index=False)

    return path
