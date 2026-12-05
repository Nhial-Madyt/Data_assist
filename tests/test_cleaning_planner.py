import pandas as pd
import json

from services.cleaning_planner import (
    validate_cleaning_plan,
    generate_cleaning_plan,
    generate_ai_cleaning_preview
)

from services.cleaning_config import (
    DEFAULT_CLEANING_CONFIG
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


print("\nTEST 1: PLAN VALIDATION")

plan = {
    "status": "ready",

    "config": {
        "drop_duplicates": True,
        "missing_strategy": "median"
    },

    "explanation": (
        "Remove duplicates and fill missing "
        "numerical values."
    ),

    "unsupported_requests": [],

    "clarification_question": ""
}

validated = validate_cleaning_plan(plan)

assert validated["status"] == "ready"

assert validated["config"]["drop_duplicates"] is True

assert validated["config"]["missing_strategy"] == "median"

assert validated["config"]["fill_category"] is False

print("PLAN VALIDATION TEST PASSED")


print("\nTEST 2: AMBIGUOUS PLAN PROTECTION")

plan = {
    "status": "needs_clarification",

    "config": {
        "drop_duplicates": True,
        "missing_strategy": "drop"
    },

    "explanation": (
        "The cleaning request requires clarification."
    ),

    "unsupported_requests": [],

    "clarification_question": (
        "Which cleaning operations do you want?"
    )
}

validated = validate_cleaning_plan(plan)

assert validated["config"] == DEFAULT_CLEANING_CONFIG

print("AMBIGUOUS PLAN PROTECTION TEST PASSED")

print("\nTEST 3: AI PLAN GENERATION")

request = (
    "Remove duplicate records, fill missing numerical "
    "values using the median, and standardize column names."
)

plan = generate_cleaning_plan(request)

print(json.dumps(plan, indent=4))

assert plan["status"] == "ready"

assert plan["config"]["drop_duplicates"] is True

assert plan["config"]["missing_strategy"] == "median"

assert plan["config"]["standardize_columns"] is True

assert plan["config"]["drop_empty_columns"] is False

assert plan["config"]["drop_empty_rows"] is False

assert plan["config"]["fill_category"] is False

print("AI PLAN GENERATION TEST PASSED")

print("\nTEST 4: AI CLEANING PREVIEW")

request = (
    "Remove completely empty columns and duplicate "
    "records. Fill missing numerical values using "
    "the median, replace missing categorical values "
    "with Unknown, and standardize column names."
)

result = generate_ai_cleaning_preview(
    df,
    request
)

plan = result["plan"]

preview = result["preview"]

print("\nAI GENERATED PLAN")

print(json.dumps(plan, indent=4))

assert plan["status"] == "ready"

assert preview is not None

print("\nCLEANING IMPACT")

print(
    json.dumps(
        preview["impact"],
        indent=4,
        default=str
    )
)

print("\nPROPOSED CLEANED DATASET")

print(preview["cleaned_dataset"])

assert preview["impact"]["rows_removed"] == 1

assert preview["impact"]["columns_removed"] == 1

assert preview["impact"]["after"]["missing_values"] == 0

assert preview["impact"]["after"]["completeness"] == 100

assert df.equals(original_df)

print("AI CLEANING PREVIEW TEST PASSED")

print("\nTEST 5: UNSUPPORTED REQUEST")

result = generate_ai_cleaning_preview(
    df,
    "Remove all outliers and normalize numerical columns."
)

print(json.dumps(result["plan"], indent=4))

assert result["plan"]["status"] == "unsupported"

assert result["preview"] is None

assert result["plan"]["config"] == DEFAULT_CLEANING_CONFIG

assert df.equals(original_df)

print("UNSUPPORTED REQUEST TEST PASSED")

print("\nTEST 6: AMBIGUOUS REQUEST")

result = generate_ai_cleaning_preview(
    df,
    "Make my dataset better."
)

assert result["plan"]["status"] == "needs_clarification"

assert result["preview"] is None

assert result["plan"]["clarification_question"].strip()

assert df.equals(original_df)

print(result["plan"]["clarification_question"])

print("AMBIGUOUS REQUEST TEST PASSED")

print("\nALL AI CLEANING PLANNER TESTS PASSED")

print("\nTEST: UNSUPPORTED CONFIGURATION PROTECTION")

plan = {
    "status": "unsupported",

    "config": {
        "constant_value": "",
        "drop_duplicates": True
    },

    "explanation": "Outlier removal is not supported.",

    "unsupported_requests": [
        "Remove outliers"
    ],

    "clarification_question": ""
}

validated = validate_cleaning_plan(plan)

assert validated["status"] == "unsupported"

assert validated["config"] == DEFAULT_CLEANING_CONFIG

assert validated["config"]["constant_value"] == "Unknown"

assert validated["config"]["drop_duplicates"] is False

print("UNSUPPORTED CONFIGURATION PROTECTION TEST PASSED")