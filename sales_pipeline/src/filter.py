import pandas as pd
from typing import Union, List

def filter_by_territory_and_month(
    df: pd.DataFrame,
    territory: Union[str, List[str]],
    year: int,
    month: int
) -> pd.DataFrame:
    """
    Filter sales data to one or more territories and a specific month/year.
    """

    df = df.copy()

    # Ensure Invoice Date is datetime
    df["Invoice Date"] = pd.to_datetime(
        df["Invoice Date"],
        errors="coerce"
    )

    # Normalize territory input to list
    if isinstance(territory, str):
        territory = [territory]

    # Filter by territory
    df = df[df["Sub Rep"].isin(territory)]

    # Filter by year and month
    df = df[
        (df["Invoice Date"].dt.year == year)
        & (df["Invoice Date"].dt.month == month)
    ]

    return df
