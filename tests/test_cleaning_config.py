import pandas as pd
import json

from services.cleaning_config import (
    validate_cleaning_config,
    describe_cleaning_config,
    apply_cleaning_config
)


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
    ]
})

original_df = df.copy(deep=True)

print("\nVALID CONFIGURATION")

config = {
    "drop_duplicates": True,
    "missing_strategy": "median",
    "standardize_columns": True,
    "fill_category": True
}

validated = validate_cleaning_config(config)

print(json.dumps(validated, indent=2))

assert validated["drop_duplicates"] is True
assert validated["missing_strategy"] == "median"
assert validated["constant_value"] == "Unknown"

print("VALID CONFIGURATION TEST PASSED")

print("\nORIGINAL DATASET")

print(df)


cleaned_df = apply_cleaning_config(df, config)


print("\nCLEANED DATASET")

print(cleaned_df)


assert len(cleaned_df) == 4

assert cleaned_df.isnull().sum().sum() == 0

assert "product_name" in cleaned_df.columns

assert "Unknown" in cleaned_df["product_name"].values

assert cleaned_df.loc[2, "revenue"] == 5000

assert cleaned_df.loc[3, "quantity"] == 80

assert df.equals(original_df)

print("CLEANING EXECUTION TEST PASSED")

print("\nINVALID CONFIGURATIONS")

invalid_configs = [
    {"missing_strategy": "mode"},

    {"drop_duplicates": "yes"},

    {"remove_outliers": True},

    {"constant_value": ""},

    {"fill_category": 1}
]

for invalid_config in invalid_configs:

    try:

        validate_cleaning_config(invalid_config)

    except ValueError as e:

        print("Rejected:", e)

    else:

        raise AssertionError(
            f"Invalid configuration accepted: "
            f"{invalid_config}"
        )

print("INVALID CONFIGURATION TESTS PASSED")

print("\nDEFAULT CONFIGURATION")

default_config = validate_cleaning_config({})

unchanged_df = apply_cleaning_config(
    df,
    default_config
)

assert unchanged_df.equals(df)

print("DEFAULT CONFIGURATION TEST PASSED")

print("\nALL CLEANING CONFIGURATION TESTS PASSED")