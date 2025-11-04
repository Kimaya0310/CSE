import pandas as pd

def clean_csv(filepath):
    df = pd.read_csv(filepath)
    df.dropna(inplace=True)                 # remove missing rows
    df.drop_duplicates(inplace=True)        # remove duplicates
    df.columns = df.columns.str.strip()     # remove extra spaces in col names
    return df
