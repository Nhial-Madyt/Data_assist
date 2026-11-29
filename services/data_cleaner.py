import pandas as pd

def remove_duplicates(df):
    return df.drop_duplicates().reset_index(drop=True)

def remove_missing_rows(df):
    cleaned_df = df.dropna(axis=0, how="any").reset_index(drop=True)
    if cleaned_df.empty:
        raise ValueError("Removing incomplete rows would result in an empty dataset." "Try a different cleaning strategy.")
    return cleaned_df
def fill_missing_mean(df):
    cleaned_df = df.copy() # Create a copy of the DataFrame to avoid modifying the original
    numeric_columns = cleaned_df.select_dtypes(include=['number']).columns
    for column in numeric_columns:
        mean_value = cleaned_df[column].mean()
        cleaned_df[column] = cleaned_df[column].fillna(mean_value)
    return cleaned_df

def detect_empty_columns(df):
    return df.columns[df.isnull().all()].tolist()

def fill_missing_median(df):
    cleaned_df = df.copy()

    numeric_columns = cleaned_df.select_dtypes(
        include="number"
    ).columns

    for column in numeric_columns:
        median_value = cleaned_df[column].median()

        cleaned_df[column] = cleaned_df[column].fillna(
            median_value
        )

    return cleaned_df


def standardize_column_names(df):
    cleaned_df = df.copy()

    cleaned_df.columns = (
        cleaned_df.columns.astype(str)
        .str.strip()
        .str.lower()
        .str.replace(r"\s+", "_", regex=True)
    )

    cleaned_df.columns = resolve_duplicate_columns(
        cleaned_df.columns
    )

    return cleaned_df


def remove_empty_columns(df):
    return df.dropna(axis=1, how="all").reset_index(drop=True)

def remove_empty_rows(df):
    return df.dropna(axis=0, how="all").reset_index(drop=True)

def detect_completely_empty_rows(df):
    return df[df.isnull().all(axis=1)]

def resolve_duplicate_columns(columns):
    used_names = set()
    unique_columns = []

    for column in columns:
        new_name = column
        counter = 1

        while new_name in used_names:
            new_name = f"{column}_{counter}"
            counter += 1

        used_names.add(new_name)
        unique_columns.append(new_name)

    return unique_columns
def fill_missing_constant(df, value="Unknown"):
    cleaned_df = df.copy()

    categorical_columns = cleaned_df.select_dtypes(
        include=["object", "string", "category"]
    ).columns

    for column in categorical_columns:
        cleaned_df[column] = (
            cleaned_df[column]
            .astype("string")
            .fillna(value)
        )

    return cleaned_df

def clean_dataset(
    df,
    drop_duplicates=True,
    missing_strategy="keep",
    standardize_columns=False,
    drop_empty_columns=False,
    drop_empty_rows=False,
    fill_category=False,
    constant_value="Unknown"
):
    cleaned_df = df.copy()

    if drop_empty_columns:
        cleaned_df = remove_empty_columns(cleaned_df)

    if drop_empty_rows:
        cleaned_df = remove_empty_rows(cleaned_df)

    if drop_duplicates:
        cleaned_df = remove_duplicates(cleaned_df)

    if missing_strategy == "drop":
        cleaned_df = remove_missing_rows(cleaned_df)

    elif missing_strategy == "mean":
        cleaned_df = fill_missing_mean(cleaned_df)

    elif missing_strategy == "median":
        cleaned_df = fill_missing_median(cleaned_df)

    if fill_category:
        cleaned_df = fill_missing_constant(
            cleaned_df, value=constant_value
        )

    if standardize_columns:
        cleaned_df = standardize_column_names(cleaned_df)

    if cleaned_df.empty:
        raise ValueError(
            "The cleaned dataset is empty. "
            "Please use other cleaning options."
        )

    if not cleaned_df.columns.is_unique:
        raise ValueError("Duplicate column names detected.")

    return cleaned_df