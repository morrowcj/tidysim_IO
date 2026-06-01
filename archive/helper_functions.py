## ---- Standalone Functions ----
import pandas as pd


def repeat_df_rows(df: pd.DataFrame, n: int) -> pd.DataFrame:
    index_rep = df.index.repeat(n)
    return df.loc[index_rep].reset_index(drop=True)

