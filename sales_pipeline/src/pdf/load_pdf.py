import camelot
import pandas as pd

def load_commission_pdf(path: str) -> pd.DataFrame:
    """
    Load all tables from a commission PDF and return a single DataFrame.
    """

    tables = camelot.read_pdf(
        path,
        pages="all",
        flavor="lattice"
    )

    if tables.n == 0:
        raise ValueError("No tables extracted from PDF.")

    dfs = [t.df for t in tables]
    df = pd.concat(dfs, ignore_index=True)

    return df
