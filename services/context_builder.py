
import json

from services.data_validator import generate_quality_summary

from services.analytics import (
    get_numerical_columns,
    get_categorical_columns,
    get_identifier_columns,
    get_numerical_summary
)

from services.insights import generate_all_insights

def build_dataset_metadata(df):

    return {
        "total_rows": df.shape[0],
        "total_columns": df.shape[1],

        "column_names": df.columns.tolist(),

        "numerical_columns": get_numerical_columns(df),

        "categorical_columns": get_categorical_columns(df),

        "identifier_columns": get_identifier_columns(df),

        "data_types": df.dtypes.astype(str).to_dict()
    }

def build_numerical_context(df):

    summary = get_numerical_summary(df)

    if summary.empty:
        return {}

    return json.loads(
        summary.to_json()
    )

def build_quality_context(df):

    summary = generate_quality_summary(df)

    missing_values = df.isnull().sum()

    missing_values = missing_values[
        missing_values > 0
    ]

    return {
        "summary": summary,

        "missing_values_by_column": (
            missing_values.to_dict()
        )
    }

def build_categorical_context(df, top_n=5):

    context = {}

    categorical_columns = get_categorical_columns(df)

    for column in categorical_columns:

        values = df[column].dropna()

        if values.empty:
            continue

        counts = values.value_counts().head(top_n)

        context[column] = {
            "unique_values": int(values.nunique()),

            "total_valid_values": len(values),

            "most_common_values": {
                str(value): int(count)
                for value, count in counts.items()
            }
        }

    return context

def build_dataset_context(df):

    insights = generate_all_insights(df)

    context = {
        "metadata": build_dataset_metadata(df),

        "data_quality": build_quality_context(df),

        "numerical_statistics": build_numerical_context(df),

        "categorical_statistics": build_categorical_context(df),

        "automatic_insights": insights
    }

    return json.dumps(
        context,
        indent=2,
        default=str
    )