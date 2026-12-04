import pandas as pd
import json

from services.privacy import (
    detect_sensitive_columns,
    create_ai_safe_dataset,
    generate_privacy_summary
)


df = pd.DataFrame({
    "Employee ID": [1, 2, 3],
    "EmployeeName": ["A", "B", "C"],
    "Email": [
        "a@example.com",
        "b@example.com",
        "c@example.com"
    ],
    "Department": ["IT", "Finance", "IT"],
    "Salary": [75000, 82000, 68000],
    "Region": ["Calgary", "Regina", "Edmonton"],
    "Revenue": [5000, 6000, 7000]
})


print("\nSENSITIVE COLUMNS")

print(detect_sensitive_columns(df))


print("\nAI SAFE DATASET")

safe_df = create_ai_safe_dataset(df)

print(safe_df)


print("\nPRIVACY SUMMARY")

print(json.dumps(
    generate_privacy_summary(df),
    indent=2
))


print("\nMANUAL EXCLUSION")

safe_df = create_ai_safe_dataset(
    df,
    excluded_columns=["Region"]
)

print(safe_df)


assert "Employee ID" not in safe_df.columns
assert "EmployeeName" not in safe_df.columns
assert "Email" not in safe_df.columns
assert "Salary" not in safe_df.columns
assert "Region" not in safe_df.columns

assert "Department" in safe_df.columns
assert "Revenue" in safe_df.columns

assert len(df.columns) == 7

print("\nALL PRIVACY TESTS PASSED")