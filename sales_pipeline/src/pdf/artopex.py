import re
from pathlib import Path
from pypdf import PdfReader
import pandas as pd
from datetime import date

# Storage intentionally disabled until you explicitly re-enable
# from ..store_betsy import append_betsy_month


# -----------------------------
# PDF TEXT EXTRACTION
# -----------------------------
def extract_text(pdf_path: Path) -> list[str]:
    reader = PdfReader(str(pdf_path))
    text = "\n".join(page.extract_text() or "" for page in reader.pages)
    return text.splitlines()


# -----------------------------
# REP HEADER DETECTION (ARTOPEX)
# -----------------------------
def is_rep_header(line: str) -> bool:
    """
    Example:
    '5651 BETSY & MELESSA (AL) 5651 WITSales rep'
    """
    u = line.upper()
    return "WITSALES REP" in u and (
        "BETSY" in u or "MELISSA" in u or "MELESSA" in u
    )


def parse_reps_from_header(line: str) -> list[str]:
    """
    Extract rep names from header.
    Handles known spelling inconsistencies.
    """
    u = line.upper()
    reps = []

    if "BETSY" in u:
        reps.append("Betsy Lindell")

    if "MELISSA" in u or "MELESSA" in u:
        reps.append("Melissa Redditt")

    return reps


# -----------------------------
# MONEY PARSING (DECIMAL-COMMA SAFE)
# -----------------------------
def parse_money(token: str):
    """
    Converts values like:
    742,29  -> 742.29
    1,761.59 (normal) -> 1761.59
    """
    token = token.strip()

    # Decimal-comma case
    if token.count(",") == 1 and token.count(".") == 0:
        token = token.replace(",", ".")

    # Remove thousands separators
    token = token.replace(",", "")

    try:
        return float(token)
    except ValueError:
        return None


# -----------------------------
# CORE EXTRACTION (LOCKED)
# -----------------------------
def extract_betsy_sections(pdf_path: Path):
    """
    LOCKED LOGIC:
    - Uses CUSTOMER TOTAL rows only
    - Ignores invoice totals & line items
    - Decimal-comma safe
    - Betsy-only vs shared split via rep headers
    """

    lines = extract_text(pdf_path)

    betsy_only_total = 0.0
    shared_total = 0.0
    shared_with = set()
    customer_total_lines = []

    current_reps = []
    inside_betsy_block = False

    for line in lines:
        upper = line.upper()

        # -------------------------
        # Detect rep header
        # -------------------------
        if is_rep_header(line):
            current_reps = parse_reps_from_header(line)
            inside_betsy_block = "Betsy Lindell" in current_reps
            continue

        if not inside_betsy_block:
            continue

        # -------------------------
        # Customer Total rows ONLY
        # -------------------------
        if "CUSTOMER TOTAL" not in upper:
            continue

        # Extract all numeric values
        numbers = re.findall(r"\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{2})", line)
        if not numbers:
            continue

        # Commission amount = LAST numeric value on row
        value = parse_money(numbers[-1])
        if value is None or value == 0:
            continue

        customer_total_lines.append(line.strip())

        if len(current_reps) == 1:
            betsy_only_total += value
        else:
            shared_total += value
            for r in current_reps:
                if r != "Betsy Lindell":
                    shared_with.add(r)

    return {
        "betsy_only_commission": round(betsy_only_total, 2),
        "shared_commission": round(shared_total, 2),
        "shared_with": sorted(shared_with),
        "customer_total_lines": customer_total_lines
    }


# -----------------------------
# FACT TABLE
# -----------------------------
def betsy_rows_to_dataframe(rows: list[str], period: str) -> pd.DataFrame:
    df = pd.DataFrame({"raw_text": rows})
    df["factory"] = "artopex"
    df["period"] = period
    df["ingested_at"] = date.today().isoformat()
    return df


# -----------------------------
# MAIN
# -----------------------------
if __name__ == "__main__":
    pdf_path = Path("data/raw/October 2025 WIT rep. comm..pdf")
    period = "2025-10"

    result = extract_betsy_sections(pdf_path)

    print("\n✅ BETSY-ONLY COMMISSION:", result["betsy_only_commission"])
    print("🤝 SHARED COMMISSION:", result["shared_commission"])
    print("👥 SHARED WITH:", result["shared_with"])
    print("📄 CUSTOMER TOTAL LINES:", len(result["customer_total_lines"]))

    # 🔓 Enable once you're ready
    # append_betsy_month(
    #     period=period,
    #     commission_total=result["betsy_only_commission"] + result["shared_commission"],
    #     line_items=result["customer_total_lines"]
    # )

    if result["customer_total_lines"]:
        df = betsy_rows_to_dataframe(result["customer_total_lines"], period)
        out = Path(f"data/fact/artopex_betsy_{period.replace('-', '_')}.parquet")
        df.to_parquet(out, index=False)
        print(f"\n📦 SAVED FACT TABLE → {out}")
