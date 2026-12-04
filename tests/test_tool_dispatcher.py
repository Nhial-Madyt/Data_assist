import pandas as pd
import json

from services.tool_dispatcher import (
    execute_tool_safe
)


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
        5000,
        3000,
        4000,
        6000,
        2000,
        7000
    ],

    "Quantity": [
        100, 60, 80, 120, 40, 140
    ]
})

print("\nVALID AGGREGATION")

result = execute_tool_safe(
    df,
    "calculate_aggregate",
    {
        "column": "Revenue",
        "operation": "sum"
    }
)

print(json.dumps(result, indent=2))

assert result["success"] is True
assert result["result"]["result"] == 27000

print("\nCONDITIONAL AGGREGATION")

result = execute_tool_safe(
    df,
    "calculate_filtered_aggregate",
    {
        "column": "Revenue",
        "operation": "sum",
        "filter_column": "Region",
        "filter_operator": "eq",
        "filter_value": "Calgary"
    }
)

print(json.dumps(result, indent=2))

assert result["success"] is True
assert result["result"]["result"] == 9000

print("\nUNSUPPORTED FUNCTION")

result = execute_tool_safe(
    df,
    "delete_dataset",
    {}
)

print(json.dumps(result, indent=2))

assert result["success"] is False

print("\nMISSING ARGUMENT")

result = execute_tool_safe(
    df,
    "calculate_aggregate",
    {
        "column": "Revenue"
    }
)

print(json.dumps(result, indent=2))

assert result["success"] is False

print("\nINVALID COLUMN")

result = execute_tool_safe(
    df,
    "calculate_aggregate",
    {
        "column": "Profit",
        "operation": "sum"
    }
)

print(json.dumps(result, indent=2))

assert result["success"] is False


print("\nUNEXPECTED ARGUMENT")

result = execute_tool_safe(
    df,
    "calculate_aggregate",
    {
        "column": "Revenue",
        "operation": "sum",
        "unexpected": True
    }
)

print(json.dumps(result, indent=2))

assert result["success"] is False

from services.tool_dispatcher import limit_tool_result


large_result = {
    "results": [
        {"group": f"Category_{i}", "result": i}
        for i in range(100)
    ]
}

limited = limit_tool_result(large_result)

assert len(limited["results"]) == 50
assert limited["truncated"] is True
assert limited["original_result_count"] == 100
assert limited["returned_result_count"] == 50

print("\nRESULT LIMIT TEST PASSED")

print("\nALL DISPATCHER TESTS PASSED")
