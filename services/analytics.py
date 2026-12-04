import pandas as pd
import plotly.express as px
import re # this is for regular expressions, used in get_identifier_columns function

def get_numerical_summary(df):
    numeric_df = df.select_dtypes(include="number")

    identifier_columns = get_identifier_columns(df)
    numeric_df = numeric_df.drop(columns=identifier_columns, errors='ignore')
    if numeric_df.empty:
        return pd.DataFrame()

    return numeric_df.describe().round(2)

def get_categorical_summary(df):
    categorical_df = df.select_dtypes(
        include=["object", "string", "category"]
    )

    if categorical_df.empty:
        return pd.DataFrame()

    summary = categorical_df.describe().T

    summary["missing"] = categorical_df.isnull().sum()

    return summary


def get_identifier_columns(df):
    identifiers = []

    for column in df.columns:

        name = str(column).strip().lower()
        name = re.sub(r"[\s-]+", "_", name)

        if (
            name == "id"
            or name.startswith("id_")
            or name.endswith("_id")
        ):
            identifiers.append(column)

    return identifiers

def get_numerical_columns(df):

    numerical_columns = (
        df.select_dtypes(include="number")
        .columns.tolist()
    )

    identifier_columns = get_identifier_columns(df)

    return [
        column for column in numerical_columns
        if column not in identifier_columns
    ]

def get_categorical_columns(df):
    return df.select_dtypes(include = ["object","string","category"]).columns.tolist()


def create_bar_chart(df, x_column, y_column):
    grouped_df = (
        df.groupby(x_column, observed=True)[y_column]
        .sum(min_count=1)
        .reset_index()
    )

    fig = px.bar(
        grouped_df,
        x=x_column,
        y=y_column,
        title=f"Total {y_column} by {x_column}",
        color=x_column
    )

    return fig

def create_histogram(df, column, bins=20):
    fig = px.histogram(
        df,
        x=column,
        nbins=bins,
        title=f"Distribution of {column}"
    )

    return fig

def create_pie_chart(df, column):
    counts = (
        df[column]
        .value_counts()
        .reset_index()
    )

    counts.columns = [column, "Count"]

    fig = px.pie(
        counts,
        names=column,
        values="Count",
        title=f"Distribution of {column}"
    )

    return fig
def create_scatter_plot(df, x_column, y_column):
    fig = px.scatter(
        df,
        x=x_column,
        y=y_column,
        title=f"{y_column} vs {x_column}"
    )

    return fig

def create_box_plot(df, column):
    fig = px.box(
        df,
        y=column,
        title=f"Box Plot of {column}",
        points="outliers"
    )

    return fig


def detect_outliers(df, column, multiplier=1.5):
    values = df[column].dropna()

    if values.empty:
        raise ValueError(
            "The selected column contains no valid values."
        )

    q1 = values.quantile(0.25)
    q3 = values.quantile(0.75)

    iqr = q3 - q1

    lower_bound = q1 - multiplier * iqr
    upper_bound = q3 + multiplier * iqr

    outliers = df[
        (df[column] < lower_bound) |
        (df[column] > upper_bound)
    ]

    return outliers

def get_outlier_summary(df, column, multiplier=1.5):
    values = df[column].dropna()

    if values.empty:
        raise ValueError(
            "The selected column contains no valid values."
        )

    q1 = values.quantile(0.25)
    q3 = values.quantile(0.75)

    iqr = q3 - q1

    lower_bound = q1 - multiplier * iqr
    upper_bound = q3 + multiplier * iqr

    outliers = detect_outliers(
        df, column, multiplier
    )

    return {
        "total_values": len(values),
        "outlier_count": len(outliers),
        "outlier_percentage": round(
            len(outliers) / len(values) * 100, 2
        ),
        "q1": round(q1, 2),
        "q3": round(q3, 2),
        "iqr": round(iqr, 2),
        "lower_bound": round(lower_bound, 2),
        "upper_bound": round(upper_bound, 2)
    }