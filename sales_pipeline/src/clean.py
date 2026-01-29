import pandas as pd

def normalize_ytd_detail_headers(df_raw: pd.DataFrame) -> pd.DataFrame:
    """
    Normalize the YTD SALES DETAIL sheet into a clean, machine-usable table.
    """

    # 1) Extract the row that contains the real column names
    header_row = df_raw.iloc[7]

    # 2) Keep only the rows BELOW the header (actual data)
    df = df_raw.iloc[8:].copy()

    # 3) Assign the real column names
    df.columns = header_row

    # 4) Drop rows that are completely empty
    df = df.dropna(how="all")

    # 5) Reset the index so row numbers start at 0 again
    df = df.reset_index(drop=True)

    # -------- NEW PART BELOW --------

    # 6) Drop columns with no header (NaN column names)
    df = df.loc[:, df.columns.notna()]

    # 7) Clean column names: convert to string and strip whitespace
    df.columns = (
        df.columns
        .astype(str)
        .str.strip()
    )

    return df
