from src.pdf.load_pdf import load_commission_pdf
from src.pdf.clean_pdf import clean_commission_pdf, extract_betsy_total_commission

pdf_path = "data/raw/11 CARNEGIE OCT.pdf"

df_raw = load_commission_pdf(pdf_path)
print("RAW SHAPE:", df_raw.shape)
print(df_raw.head(10))

df_clean = clean_commission_pdf(df_raw)
print("\n--- CLEAN PREVIEW (first 8 rows) ---")
print(df_clean.head(8))

print("\n--- COLUMNS ---")
print(df_clean.columns)


print("CLEAN SHAPE:", df_clean.shape)
print(df_clean.head(10))

print("COLUMNS:", df_clean.columns.tolist())

total = extract_betsy_total_commission(df_clean)
print("BETSY TOTAL:", total)

