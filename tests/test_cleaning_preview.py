import pandas as pd
import json

from services.cleaning_preview import preview_cleaning


df = pd.DataFrame({

    "Product Name": [
        "Fertilizer",
        "Seeds",
        "Fertilizer",
        "Fertilizer",
        None
    ],

    "Region": [
        "Calgary",
        "Regina",
        "Edmonton",
        "Edmonton",
        "Calgary"
    ],

    "Revenue": [
        5000,
        3000,
        None,
        None,
        7000
    ],

    "Quantity": [
        100,
        60,
        80,
        80,
        None
    ],

    "Empty Column": [
        None,
        None,
        None,
        None,
        None
    ]
})

original_df = df.copy(deep=True)

print("\nTEST 1: CLEANING PREVIEW")

config = {
    "drop_duplicates": True,
    "missing_strategy": "median",
    "standardize_columns": True,
    "drop_empty_columns": True,
    "fill_category": True
}

preview = preview_cleaning(df, config)

print("\nPROPOSED OPERATIONS")

for operation in preview["operations"]:

    print("-", operation)


print("\nCLEANING IMPACT")

print(
    json.dumps(
        preview["impact"],
        indent=4,
        default=str
    )
)


print("\nCOLUMN CHANGES")

print(
    json.dumps(
        preview["column_changes"],
        indent=4
    )
)


print("\nWARNINGS")

for warning in preview["warnings"]:

    print(
        warning["severity"],
        ":",
        warning["message"]
    )


print("\nCLEANED DATASET")

print(preview["cleaned_dataset"])


impact = preview["impact"]

assert impact["rows_removed"] == 1

assert impact["columns_removed"] == 1

assert impact["row_loss_percentage"] == 20.0

assert impact["column_loss_percentage"] == 20.0

assert impact["missing_values_reduced"] == 9

assert impact["duplicates_reduced"] == 1

assert impact["after"]["missing_values"] == 0

assert impact["after"]["completeness"] == 100.0

assert impact["completeness_improvement"] == 36.0

assert preview["has_changes"] is True

assert df.equals(original_df)

assert preview["column_changes"]["removed_columns"] == [
    "Empty Column"
]

assert len(
    preview["column_changes"]["renamed_columns"]
) == 4

print("\nCLEANING PREVIEW TEST PASSED")

print("\nTEST 2: SIGNIFICANT DATA LOSS")

config = {
    "drop_empty_columns": True,
    "missing_strategy": "drop"
}

preview = preview_cleaning(df, config)

impact = preview["impact"]

assert impact["rows_removed"] == 3

assert impact["row_loss_percentage"] == 60.0

assert any(
    warning["severity"] == "high"
    for warning in preview["warnings"]
)

assert df.equals(original_df)

print("\nSIGNIFICANT DATA LOSS TEST PASSED")

print("\nTEST 3: NO CLEANING OPERATIONS")

preview = preview_cleaning(df, {})

assert preview["has_changes"] is False

assert preview["impact"]["rows_removed"] == 0

assert preview["impact"]["columns_removed"] == 0

assert preview["impact"]["missing_values_reduced"] == 0

assert preview["cleaned_dataset"].equals(df)

assert df.equals(original_df)

print("\nNO CLEANING OPERATIONS TEST PASSED")

print("\nTEST 4: EMPTY CLEANING RESULT")

config = {
    "missing_strategy": "drop"
}

try:

    preview_cleaning(df, config)

except ValueError as e:

    print("Correctly rejected:", e)

else:

    raise AssertionError(
        "Cleaning should not produce an empty dataset."
    )

assert df.equals(original_df)

print("\nEMPTY CLEANING RESULT TEST PASSED")

print("\nALL CLEANING PREVIEW TESTS PASSED")