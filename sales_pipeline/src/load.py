import pandas as pd

def load_ytd_sales_detail(path: str) -> pd.DataFrame:
    """
    Load the 'YTD SALES DETAIL' sheet from the commission workbook.
    This function does ONE thing only: read the sheet into memory.
    """
    return pd.read_excel(path, sheet_name="YTD SALES DETAIL")
