import json
import pandas as pd

from types import SimpleNamespace

from services.ai_service import handle_function_call
from services.privacy import create_ai_safe_dataset


df = pd.DataFrame({
    "ID": [1, 2, 3, 4, 5, 6],

    "Region": [
        "Calgary",
        "Edmonton",
        "Calgary",
        "Regina",
        "Edmonton",
        "Regina"
    ],

    "Revenue": [
        5000, 3000, 4000,
        6000, 2000, 7000
    ],

    "Quantity": [
        100, 60, 80,
        120, 40, 140
    ]
})

approved_df = create_ai_safe_dataset(df)


tool_call = SimpleNamespace(
    name="calculate_filtered_aggregate",

    arguments=json.dumps({
        "column": "Revenue",
        "operation": "sum",
        "filter_column": "Region",
        "filter_operator": "eq",
        "filter_value": "Calgary"
    }),

    call_id="test_call_001"
)


output = handle_function_call(
    approved_df,
    tool_call
)

print(json.dumps(output, indent=2))


result = json.loads(output["output"])

assert output["type"] == "function_call_output"

assert output["call_id"] == "test_call_001"

assert result["success"] is True

assert result["result"]["result"] == 9000


print("\nFUNCTION CALL HANDLER TEST PASSED")

restricted_call = SimpleNamespace(
    name="get_unique_values",

    arguments=json.dumps({
        "column": "ID",
        "limit": 10
    }),

    call_id="test_call_002"
)

output = handle_function_call(
    approved_df,
    restricted_call
)

result = json.loads(output["output"])

assert result["success"] is False

print(json.dumps(result, indent=2))

print("\nRESTRICTED COLUMN TEST PASSED")