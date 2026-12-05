from services.cleaning_config import (
    validate_cleaning_config,
    describe_cleaning_config,
    apply_cleaning_config
)

from services.data_validator import (
    generate_quality_summary
)

MODERATE_LOSS_THRESHOLD = 10

HIGH_LOSS_THRESHOLD = 30

def calculate_cleaning_impact(original_df, cleaned_df):

    before = generate_quality_summary(original_df)

    after = generate_quality_summary(cleaned_df)

    rows_removed = (
        before["total_rows"] - after["total_rows"]
    )

    columns_removed = (
        before["total_columns"] - after["total_columns"]
    )

    missing_values_reduced = (
        before["missing_values"] - after["missing_values"]
    )

    duplicates_reduced = (
        before["duplicate_rows"] - after["duplicate_rows"]
    )

    completeness_improvement = round(
        after["completeness"] - before["completeness"],
        2
    )

    row_loss_percentage = round(
        rows_removed / before["total_rows"] * 100,
        2
    ) if before["total_rows"] > 0 else 0.0

    column_loss_percentage = round(
        columns_removed / before["total_columns"] * 100,
        2
    ) if before["total_columns"] > 0 else 0.0

    return {
        "before": before,
        "after": after,
        "rows_removed": rows_removed,
        "columns_removed": columns_removed,
        "missing_values_reduced": missing_values_reduced,
        "duplicates_reduced": duplicates_reduced,
        "completeness_improvement": completeness_improvement,
        "row_loss_percentage": row_loss_percentage,
        "column_loss_percentage": column_loss_percentage
    }


def detect_column_changes(original_df, cleaned_df, config):

    config = validate_cleaning_config(config)

    original_columns = original_df.columns.tolist()

    removed_columns = []

    if config["drop_empty_columns"]:

        removed_columns = [
            column
            for column in original_columns
            if original_df[column].isna().all()
        ]

    remaining_columns = [
        column
        for column in original_columns
        if column not in removed_columns
    ]

    cleaned_columns = cleaned_df.columns.tolist()

    renamed_columns = []

    if len(remaining_columns) != len(cleaned_columns):

        raise ValueError(
            "Unable to determine column changes."
        )

    for old_name, new_name in zip(
        remaining_columns,
        cleaned_columns
    ):

        if old_name != new_name:

            renamed_columns.append({
                "original": old_name,
                "cleaned": new_name
            })

    return {
        "removed_columns": removed_columns,
        "renamed_columns": renamed_columns
    }


def generate_cleaning_warnings(impact, config):

    config = validate_cleaning_config(config)

    warnings = []

    row_loss = impact["row_loss_percentage"]

    column_loss = impact["column_loss_percentage"]

    if row_loss >= HIGH_LOSS_THRESHOLD:

        warnings.append({
            "severity": "high",
            "message": (
                f"Cleaning removes {row_loss}% of records. "
                "Review the potential loss of information."
            )
        })

    elif row_loss >= MODERATE_LOSS_THRESHOLD:

        warnings.append({
            "severity": "moderate",
            "message": (
                f"Cleaning removes {row_loss}% of records."
            )
        })

    if column_loss >= HIGH_LOSS_THRESHOLD:

        warnings.append({
            "severity": "high",
            "message": (
                f"Cleaning removes {column_loss}% of columns."
            )
        })

    elif column_loss >= MODERATE_LOSS_THRESHOLD:

        warnings.append({
            "severity": "moderate",
            "message": (
                f"Cleaning removes {column_loss}% of columns."
            )
        })

    if impact["after"]["missing_values"] > 0:

        warnings.append({
            "severity": "info",
            "message": (
                "The cleaned dataset still contains "
                "missing values."
            )
        })

    if impact["after"]["duplicate_rows"] > 0:

        warnings.append({
            "severity": "info",
            "message": (
                "The cleaned dataset still contains "
                "duplicate records."
            )
        })

    if config["missing_strategy"] in {"mean", "median"}:

        warnings.append({
            "severity": "info",
            "message": (
                "Numerical imputation may affect statistical "
                "distributions and relationships between variables."
            )
        })

    if (
        config["missing_strategy"] == "drop"
        and config["fill_category"]
    ):

        warnings.append({
            "severity": "moderate",
            "message": (
                "Incomplete rows are removed before categorical "
                "values are filled. Categorical filling may "
                "therefore have no effect."
            )
        })

    return warnings


def preview_cleaning(df, config):

    if df.empty:

        raise ValueError(
            "Cannot preview cleaning on an empty dataset."
        )

    if not df.columns.is_unique:

        raise ValueError(
            "Resolve duplicate column names before "
            "generating a cleaning preview."
        )

    validated_config = validate_cleaning_config(config)

    cleaned_df = apply_cleaning_config(
        df.copy(deep=True),
        validated_config
    )

    impact = calculate_cleaning_impact(
        df,
        cleaned_df
    )

    column_changes = detect_column_changes(
        df,
        cleaned_df,
        validated_config
    )

    warnings = generate_cleaning_warnings(
        impact,
        validated_config
    )

    operations = describe_cleaning_config(
        validated_config
    )

    return {
        "config": validated_config,
        "operations": operations,
        "impact": impact,
        "column_changes": column_changes,
        "warnings": warnings,
        "cleaned_dataset": cleaned_df,
        "has_changes": not df.equals(cleaned_df)
    }