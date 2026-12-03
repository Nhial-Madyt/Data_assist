from services.data_validator import generate_quality_summary

from services.analytics import (
    get_numerical_columns,
    get_categorical_columns,
    detect_outliers
)

def generate_overview_insights(df):
    insights = []

    rows, columns = df.shape

    numerical_columns = get_numerical_columns(df)
    categorical_columns = get_categorical_columns(df)

    insights.append(
        f"The dataset contains {rows:,} records "
        f"and {columns} columns."
    )

    insights.append(
        f"There are {len(numerical_columns)} numerical "
        f"columns and {len(categorical_columns)} "
        f"categorical columns."
    )

    return insights

def generate_quality_insights(df):
    insights = []

    summary = generate_quality_summary(df)

    insights.append(
        f"The dataset has a completeness score "
        f"of {summary['completeness']}%."
    )

    if summary["duplicate_rows"] > 0:
        insights.append(
            f"Found {summary['duplicate_rows']} "
            f"duplicate records."
        )

    missing_values = df.isnull().sum()

    for column, count in missing_values.items():

        if count > 0:
            percentage = count / len(df) * 100

            insights.append(
                f"'{column}' contains {count} missing "
                f"values ({percentage:.2f}% of records)."
            )

    if summary["missing_values"] == 0:
        insights.append(
            "No missing values were detected."
        )

    return insights

def generate_numerical_insights(df):
    insights = []

    numerical_columns = get_numerical_columns(df)

    for column in numerical_columns:

        values = df[column].dropna()

        if values.empty:
            continue

        mean_value = values.mean()
        median_value = values.median()
        min_value = values.min()
        max_value = values.max()

        insights.append(
            f"'{column}' has an average of "
            f"{mean_value:,.2f}, a median of "
            f"{median_value:,.2f}, and ranges from "
            f"{min_value:,.2f} to {max_value:,.2f}."
        )

    return insights