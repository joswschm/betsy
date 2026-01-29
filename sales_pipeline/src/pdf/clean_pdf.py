import pandas as pd


def clean_commission_pdf(df_raw: pd.DataFrame) -> pd.DataFrame:
    """
    Clean raw Camelot PDF output.
    Preserves ALL rows and columns for downstream analysis.
    """

    df = df_raw.copy()

    # Standardize column names
    df.columns = [f"col_{i}" for i in range(len(df.columns))]

    # Drop fully empty rows
    df = df.dropna(how="all")

    # Strip whitespace
    df = df.applymap(lambda x: str(x).strip() if pd.notnull(x) else x)

    df.reset_index(drop=True, inplace=True)
    return df

def extract_betsy_total_commission(df):
    """
    Extract Betsy Lindell Total commission by locating the summary block.
    """

    # 1) Locate the row that contains 'BETSY LINDELL Total'
    betsy_idx = None
    betsy_col = None

    for i, row in df.iterrows():
        for col in df.columns:
            if "BETSY LINDELL Total" in str(row[col]).upper():
                betsy_idx = i
                betsy_col = col
                break
        if betsy_idx is not None:
            break

    if betsy_idx is None:
        raise ValueError("❌ BETSY LINDELL Total row not found in PDF")

    # 2) Walk UP to find the header row containing 'Comm Value'
    header_idx = None
    for j in range(betsy_idx, max(betsy_idx - 15, -1), -1):
        for col in df.columns:
            if "COMM VALUE" in str(df.loc[j, col]).upper():
                header_idx = j
                header_col = col
                break
        if header_idx is not None:
            break

    if header_idx is None:
        raise ValueError("❌ Comm Value header not found above Betsy total")

    # 3) The commission value is in the SAME COLUMN as the header
    value = df.loc[betsy_idx, header_col]

    return value
