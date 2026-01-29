from src.load import load_ytd_sales_detail
from src.clean import normalize_ytd_detail_headers
from src.filter import filter_by_territory_and_month
from src.aggregate import aggregate_orders
from src.persist import persist_fact_table
from src.export import export_monthly_orders

PATH = "data/raw/monthly_report.xlsx"

# -----------------------
# INGEST + CLEAN (ALL DATA)
# -----------------------
df_raw = load_ytd_sales_detail(PATH)
df_clean = normalize_ytd_detail_headers(df_raw)

# -----------------------
# PERSIST FACT TABLE
# -----------------------
fact_path = persist_fact_table(
    df_clean,
    source_name="factory_upload"
)

print(f"[OK] Fact table saved → {fact_path}")

# -----------------------
# DERIVE MONTHLY VIEW
# -----------------------
df_month = filter_by_territory_and_month(
    df_clean,
    territory=["Tennessee", "Alabama"],
    year=2025,
    month=10
)


# -----------------------
# AGGREGATE TO ORDERS
# -----------------------
df_orders = aggregate_orders(df_month)

# -----------------------
# EXPORT CLIENT REPORT
# -----------------------
output_file = export_monthly_orders(
    df_orders,
filename="TN_AL_2025_10_Orders.xlsx"
)

print(f"[OK] Monthly report exported → {output_file}")
