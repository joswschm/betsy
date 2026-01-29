import pandas as pd

def aggregate_orders(df: pd.DataFrame) -> pd.DataFrame:
    """
    Aggregate line-item sales into order-level summaries.

    Assumptions (confirmed):
    - 'Commission' column is a COMMISSION RATE (e.g. 6, 8, 10 or 0.06, 0.08, 0.10)
    - Commission dollars must be computed as:
        Total Price × Commission Rate
    """

    df = df.copy()

    # --- Ensure numeric types ---
    df["Total Price"] = pd.to_numeric(df["Total Price"], errors="coerce")
    df["Commission"] = pd.to_numeric(df["Commission"], errors="coerce")

    # --- Normalize commission to decimal rate ---
    # If commission is 6 / 8 / 10 → convert to 0.06 / 0.08 / 0.10
    df["Commission Rate"] = df["Commission"]
    df.loc[df["Commission Rate"] > 1, "Commission Rate"] /= 100.0

    # --- Line-level commission dollars ---
    df["Commission Dollars"] = df["Total Price"] * df["Commission Rate"]

    # --- Aggregate to order level ---
    aggregated = (
        df
        .groupby("CO Num", as_index=False)
        .agg({
            "CustName": "first",
            "Proj # / Name": "first",
            "Sub Rep": "first",
            "Invoice Date": "min",
            "Total Price": "sum",
            "Commission Dollars": "sum",
        })
        .rename(columns={
            "Total Price": "Sale Amount",
            "Commission Dollars": "Commission Amount",
        })
    )

    # --- Effective (weighted) commission rate per order ---
    aggregated["Effective Commission Rate"] = (
        aggregated["Commission Amount"] / aggregated["Sale Amount"]
    )

    return aggregated
