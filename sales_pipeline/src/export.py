from pathlib import Path
import pandas as pd

PROCESSED_DIR = Path("data/processed")

def export_monthly_orders(
    df_orders: pd.DataFrame,
    filename: str
) -> Path:
    """
    Format and export the client-facing monthly order report.
    """

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    # Select and rename columns for the client
    df_final = df_orders[[
        "CO Num",
        "CustName",
        "Proj # / Name",
        "Invoice Date",
        "Sale Amount",
        "Commission Amount",
    ]].rename(columns={
        "CO Num": "Order ID",
        "CustName": "Dealer / Customer",
        "Proj # / Name": "End User / Project",
        "Invoice Date": "Invoice Date",
        "Sale Amount": "Sale Amount ($)",
        "Commission Amount": "Commission Amount ($)",
    })

    # Format currency fields
    df_final["Sale Amount ($)"] = df_final["Sale Amount ($)"].round(2)
    df_final["Commission Amount ($)"] = df_final["Commission Amount ($)"].round(2)

    # Sort for readability (optional but nice)
    df_final = df_final.sort_values("Invoice Date")

    # Export to Excel
    output_path = PROCESSED_DIR / filename
    df_final.to_excel(output_path, index=False)

    return output_path
