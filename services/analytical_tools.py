import pandas as pd

from services.analytics import get_identifier_columns


ALLOWED_OPERATIONS = {
    "sum",
    "mean",
    "median",
    "min",
    "max",
    "count"
}
ALLOWED_OPERATORS = {
    "eq",
    "ne",
    "gt",
    "gte",
    "lt",
    "lte",
    "contains",
    "is_null",
    "not_null"
}

def validate_column(df, column):

    if column not in df.columns:

        raise ValueError(
            f"Column '{column}' does not exist."
        )

def validate_numerical_column(df, column):

    validate_column(df, column)

    if column in get_identifier_columns(df):

        raise ValueError(
            f"'{column}' is an identifier, "
            "not a numerical measurement."
        )

    if not pd.api.types.is_numeric_dtype(df[column]):

        raise ValueError(
            f"Column '{column}' is not numerical."
        )

def validate_operation(operation):

    if operation not in ALLOWED_OPERATIONS:

        raise ValueError(
            f"Unsupported operation: '{operation}'."
        )

def validate_operator(operator):

    if operator not in ALLOWED_OPERATORS:

        raise ValueError(
            f"Unsupported operator: '{operator}'."
        )
    

def calculate_aggregate(df, column, operation):

    validate_column(df, column)

    validate_operation(operation)

    if operation != "count":
        validate_numerical_column(df, column)

    values = df[column].dropna()

    if values.empty and operation != "count":

        raise ValueError(
            f"Column '{column}' contains no valid values."
        )

    if operation == "count":

        result = int(values.count())

    else:

        result = float(values.agg(operation))

    return {
        "column": column,
        "operation": operation,
        "result": result,
        "valid_records": int(len(values)),
        "missing_records": int(df[column].isna().sum())
    }

def group_by_aggregate(
    df,
    group_column,
    value_column,
    operation
):

    validate_column(df, group_column)

    validate_column(df, value_column)

    validate_operation(operation)

    if operation != "count":

        validate_numerical_column(df, value_column)

    groups = df.groupby(
        group_column,
        observed=True,
        dropna=False
    )[value_column]

    if operation == "sum":

        aggregated = groups.sum(min_count=1)

    else:

        aggregated = groups.agg(operation)

    grouped_df = (
        aggregated
        .reset_index(name="result")
        .sort_values(
            by="result",
            ascending=False,
            na_position="last"
        )
    )

    results = []

    for _, row in grouped_df.iterrows():

        group_value = row[group_column]

        result_value = row["result"]

        results.append({
            "group": (
                None if pd.isna(group_value)
                else str(group_value)
            ),
            "result": (
                None if pd.isna(result_value)
                else float(result_value)
            )
        })

    return {
        "group_column": group_column,
        "value_column": value_column,
        "operation": operation,
        "total_groups": len(results),
        "results": results
    }

def filter_records(df, column, operator, value=None):

    validate_column(df, column)

    validate_operator(operator)

    series = df[column]

    if operator == "is_null":
        return df[series.isna()].copy()

    if operator == "not_null":
        return df[series.notna()].copy()

    if value is None:
        raise ValueError(
            "A comparison value is required."
        )

    if operator in {"gt", "gte", "lt", "lte"}:

        validate_numerical_column(df, column)

        try:
            value = float(value)

        except (ValueError, TypeError):
            raise ValueError(
                "A numerical comparison value is required."
            )

    if operator == "eq":
        mask = series == value

    elif operator == "ne":
        mask = series != value

    elif operator == "gt":
        mask = series > value

    elif operator == "gte":
        mask = series >= value

    elif operator == "lt":
        mask = series < value

    elif operator == "lte":
        mask = series <= value

    elif operator == "contains":

        mask = series.astype("string").str.contains(
            str(value),
            case=False,
            na=False,
            regex=False
        )

    mask = mask.fillna(False) & series.notna()

    return df[mask].copy()

def count_records(
    df,
    column=None,
    operator=None,
    value=None
):

    if column is None and operator is None:

        filtered_df = df

    elif column is None or operator is None:

        raise ValueError(
            "Both column and operator are required."
        )

    else:

        filtered_df = filter_records(
            df,
            column,
            operator,
            value
        )

    count = len(filtered_df)

    total_records = len(df)

    percentage = (
        round(count / total_records * 100, 2)
        if total_records > 0
        else 0.0
    )

    return {
        "column": column,
        "operator": operator,
        "value": value,
        "matching_records": count,
        "total_records": total_records,
        "percentage": percentage
    }

def calculate_filtered_aggregate(
    df,
    column,
    operation,
    filter_column,
    filter_operator,
    filter_value=None
):

    filtered_df = filter_records(
        df,
        filter_column,
        filter_operator,
        filter_value
    )

    result = calculate_aggregate(
        filtered_df,
        column,
        operation
    )

    result["filter"] = {
        "column": filter_column,
        "operator": filter_operator,
        "value": filter_value
    }

    result["matching_records"] = len(filtered_df)

    result["total_records"] = len(df)

    return result

def get_top_categories(df, column, n=5):

    validate_column(df, column)

    if column in get_identifier_columns(df):
        raise ValueError(
            "Identifier columns are not supported."
        )

    if type(n) is not int or not 1 <= n <= 50:
        raise ValueError(
            "n must be an integer between 1 and 50."
        )

    values = df[column].dropna()

    counts = values.value_counts().head(n)

    results = []

    for category, count in counts.items():

        results.append({
            "category": str(category),
            "count": int(count),
            "percentage": round(
                count / len(values) * 100, 2
            )
        })

    return {
        "column": column,
        "total_unique_values": int(values.nunique()),
        "valid_records": len(values),
        "missing_records": int(df[column].isna().sum()),
        "results": results
    }

def get_unique_values(df, column, limit=50):

    validate_column(df, column)

    if column in get_identifier_columns(df):
        raise ValueError(
            "Identifier columns are not supported."
        )

    if type(limit) is not int or not 1 <= limit <= 50:
        raise ValueError(
            "Limit must be an integer between 1 and 50."
        )

    values = df[column].dropna()

    unique_values = values.unique()

    total_unique = len(unique_values)

    return {
        "column": column,
        "total_unique_values": total_unique,
        "returned_values": min(total_unique, limit),
        "truncated": total_unique > limit,
        "values": [
            str(value)
            for value in unique_values[:limit]
        ]
    }