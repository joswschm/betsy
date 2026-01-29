print("DEBUG: script started")

import re
from pathlib import Path
from pypdf import PdfReader

# 🔧 PDF path (confirm this is correct)
PDF_PATH = Path("data/raw/11 CARNEGIE OCT.pdf")


def extract_text(pdf_path: Path) -> str:
    reader = PdfReader(str(pdf_path))
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def extract_betsy_commission_total(text: str) -> float:
    """
    Extract the SINGLE commission value from the
    'BETSY LINDELL Total' row under the 'Comm Value' column.
    """

    lines = [l.strip() for l in text.splitlines() if l.strip()]

    # 1) Find the exact row containing 'BETSY LINDELL Total'
    target_line = None
    for line in lines:
        if re.search(r"BETSY\s+LINDELL\s+Total", line, re.IGNORECASE):
            target_line = line
            break

    if not target_line:
        raise ValueError("❌ 'BETSY LINDELL Total' row not found")

    # DEBUG — show the exact row we are parsing
    print("\n--- BETSY TOTAL ROW ---")
    print(target_line)
    print("--- END ROW ---\n")

    # 2) Extract all numeric values from that row
    # Order in PDF row is:
    # Gross USD | Net USD | Comm Rate | Comm Value
    numbers = re.findall(r"\(?\d{1,3}(?:,\d{3})*(?:\.\d{2})?\)?", target_line)

    if len(numbers) < 4:
        raise ValueError("❌ Not enough numeric columns found in Betsy Total row")

    # 3) Comm Value is the LAST numeric value on that row
    comm_value_raw = numbers[-1]

    # Normalize formatting
    comm_value = (
        comm_value_raw
        .replace(",", "")
        .replace("(", "-")
        .replace(")", "")
    )

    return float(comm_value)


if __name__ == "__main__":
    text = extract_text(PDF_PATH)
    total = extract_betsy_commission_total(text)
    print(f"BETSY TOTAL COMMISSION: ${total:,.2f}")
