import json
import inspect

from services.analytical_tools import (
    calculate_aggregate,
    group_by_aggregate,
    count_records,
    calculate_filtered_aggregate,
    get_top_categories,
    get_unique_values
)
MAX_RESULT_ITEMS = 50

MAX_RESULT_CHARACTERS = 20000

TOOL_REGISTRY = {
    "calculate_aggregate": calculate_aggregate,

    "group_by_aggregate": group_by_aggregate,

    "count_records": count_records,

    "calculate_filtered_aggregate":
        calculate_filtered_aggregate,

    "get_top_categories": get_top_categories,

    "get_unique_values": get_unique_values
}

def execute_tool(df, tool_name, arguments):

    if not isinstance(tool_name, str):
        raise ValueError(
            "Tool name must be a string."
        )

    if tool_name not in TOOL_REGISTRY:
        raise ValueError(
            f"Unsupported tool: '{tool_name}'."
        )

    if not isinstance(arguments, dict):
        raise ValueError(
            "Tool arguments must be a dictionary."
        )

    if "df" in arguments:
        raise ValueError(
            "The dataset cannot be supplied by the AI."
        )

    function = TOOL_REGISTRY[tool_name]

    # Validate function arguments
    try:

        inspect.signature(function).bind(
            df,
            **arguments
        )

    except TypeError as e:

        raise ValueError(
            f"Invalid tool arguments: {e}"
        ) from e

    # Execute the approved function
    result = function(df, **arguments)

    return result


def limit_tool_result(result):

    if not isinstance(result, dict):

        raise ValueError(
            "Tool result must be a dictionary."
        )

    limited_result = result.copy()

    for key in ["results", "values"]:

        items = limited_result.get(key)

        if isinstance(items, list):

            original_count = len(items)

            limited_result[key] = items[
                :MAX_RESULT_ITEMS
            ]

            if original_count > MAX_RESULT_ITEMS:

                limited_result["truncated"] = True

                limited_result["original_result_count"] = (
                    original_count
                )

                limited_result["returned_result_count"] = (
                    MAX_RESULT_ITEMS
                )

    serialized = json.dumps(
        limited_result,
        allow_nan=False
    )

    if len(serialized) > MAX_RESULT_CHARACTERS:

        raise ValueError(
            "Tool result is too large. "
            "Use a more specific analytical query."
        )

    return limited_result

def execute_tool_safe(df, tool_name, arguments):
    

    try:

        result = execute_tool(df, tool_name, arguments)

        result = limit_tool_result(result)
        response = {
            "success": True,
            "tool": tool_name,
            "result": result
        }

        # Ensure the response is valid JSON
        json.dumps(response, allow_nan=False)

        return response

    except (ValueError, TypeError, KeyError) as e:

        return {
            "success": False,
            "tool": str(tool_name),
            "error": str(e)
        }

