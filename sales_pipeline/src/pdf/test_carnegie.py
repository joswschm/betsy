import sys
from pathlib import Path

# 👇 add project root to Python path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(PROJECT_ROOT))

from src.pdf.carnegie import extract_betsy_commission_total

PDF_PATH = PROJECT_ROOT / "data/raw/11 CARNEGIE OCT.pdf"

if __name__ == "__main__":
    total = extract_betsy_commission_total(PDF_PATH)
    print(f"✅ BETSY COMMISSION TOTAL: ${total:,.2f}")
