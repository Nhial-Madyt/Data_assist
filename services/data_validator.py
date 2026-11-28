import pandas as pd

def detect_missing_values(df):
   return df.isnull().sum()


def detect_duplicates(df):
    return df[df.duplicated()]

def calculate_completeness(df): # calculate the completeness of the dataset
    total_cells = df.size
    missing_cells = df.isnull().sum().sum()

    if total_cells == 0:
        return 0.0

    completeness = (
        (total_cells - missing_cells) / total_cells
    ) * 100

    return round(completeness, 2)

def get_data_types(df):
    return df.dtypes.astype(str)

def generate_quality_summary(df):

    missing_values = detect_missing_values(df)
    duplicates = detect_duplicates(df)

    return {
        "total_rows": df.shape[0],
        "total_columns": df.shape[1],
        "missing_values": int(missing_values.sum()),
        "duplicate_rows": len(duplicates),
        "completeness": calculate_completeness(df)
    }