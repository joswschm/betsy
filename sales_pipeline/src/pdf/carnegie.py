import re
from pathlib import Path
from pypdf import PdfReader
import pandas as pd
from datetime import date

# ✅ Correct import (this was the main fix)
from src.store_betsy import append_betsy_month


# -----------------------------
# PDF TEXT EXTRACTION
# -----------------------------
def extract_text(pdf_path: Path) -> str:
    reader = PdfReader(str(pdf_path))
    return "\n".join(page.extract_text() or "" for page in reader.pages)


# -----------------------------
# BETSY TOTAL (AUTHORITATIVE)
# -----------------------------
def extract_betsy_commission_total(pdf_path: Path) -> float:
    """
    Extract the SINGLE commission total for Betsy Lindell
    from the 'BETSY LINDELL Total' row (Comm Value column).
    """

    text = extract_text(pdf_path)
    lines = text.splitlines()

    target_line = None
    for line in lines:
        if "BETSY LINDELL TOTAL" in line.upper():
            target_line = line
            break

    if target_line is None:
        raise ValueError("❌ BETSY LINDELL Total row not found")

    # Debug (safe to remove later)
    print("\n--- BETSY TOTAL LINE ---")
    print(target_line)
    print("--- END LINE ---\n")

    numbers = re.findall(
        r"\(?\d{1,3}(?:,\d{3})*(?:\.\d{2})\)?",
        target_line
    )

    if not numbers:
        raise ValueError("❌ No numeric values found on BETSY LINDELL Total row")

    raw = numbers[-1]
    raw = raw.replace(",", "").replace("(", "-").replace(")", "")

    return float(raw)


# -----------------------------
# BETSY LINE ITEMS (RAW FACTS)
# -----------------------------
def extract_betsy_line_items(pdf_path: Path) -> list[str]:
    """
    Extract ALL raw line-item rows belonging to Betsy Lindell.
    """

    text = extract_text(pdf_path)
    lines = text.splitlines()

    betsy_rows = []
    inside_betsy_block = False

    for line in lines:
        upper = line.upper()

        # Start capturing after Betsy's header
        if "BETSY LINDELL" in upper and "TOTAL" not in upper:
            inside_betsy_block = True
            continue

        # Stop at Betsy's total row
        if inside_betsy_block and "BETSY LINDELL TOTAL" in upper:
            break

        if inside_betsy_block:
            cleaned = line.strip()
            if cleaned:
                betsy_rows.append(cleaned)

    if not betsy_rows:
        raise ValueError("❌ No Betsy line items found")

    return betsy_rows


# -----------------------------
# FACT TABLE CREATION
# -----------------------------
def betsy_rows_to_dataframe(
    rows: list[str],
    period: str,
    factory: str = "carnegie"
) -> pd.DataFrame:
    """
    Convert Betsy line-item text rows into a FACT DataFrame.
    Raw text is preserved for later normalization / LLM use.
    """

    df = pd.DataFrame({"raw_text": rows})
    df["factory"] = factory
    df["period"] = period
    df["ingested_at"] = date.today().isoformat()

    return df


# -----------------------------
# MAIN PIPELINE ENTRY
# -----------------------------
if __name__ == "__main__":
    pdf_path = Path("data/raw/11 CARNEGIE OCT.pdf")
    period = "2025-10"

    # 1) Authoritative commission total
    total = extract_betsy_commission_total(pdf_path)
    print(f"✅ BETSY COMMISSION TOTAL: ${total:,.2f}")

    # 2) Raw Betsy line items
    rows = extract_betsy_line_items(pdf_path)
    print(f"📄 TOTAL BETSY LINE ITEMS: {len(rows)}")

    # 3) Persist MONTHLY summary (JSON history)
    append_betsy_month(
        period=period,
        commission_total=total,
        line_items=rows
    )

    # 4) Convert to FACT DataFrame
    df = betsy_rows_to_dataframe(
        rows=rows,
        period=period,
        factory="carnegie"
    )

    print("\n--- DATAFRAME PREVIEW ---")
    print(df.head())

    # 5) Persist FACT table
    out_path = Path(f"data/fact/carnegie_betsy_{period.replace('-', '_')}.parquet")
    df.to_parquet(out_path, index=False)

    print(f"\n📦 SAVED FACT TABLE → {out_path}")
