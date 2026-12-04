from services.analytical_tools import (
    ALLOWED_OPERATIONS,
    ALLOWED_OPERATORS
)



COLUMN_SCHEMA = {
    "type": "string",
    "description": "Exact column name from the approved dataset."
}


OPERATION_SCHEMA = {
    "type": "string",
    "enum": sorted(ALLOWED_OPERATIONS),
    "description": "Aggregation operation to perform."
}


OPERATOR_SCHEMA = {
    "type": "string",
    "enum": sorted(ALLOWED_OPERATORS),
    "description": "Comparison operator used to filter records."
}


VALUE_SCHEMA = {
    "type": [
        "string",
        "number",
        "boolean",
        "null"
    ],
    "description": (
        "Value used for comparison. "
        "Use null for is_null or not_null."
    )
}

def define_tool(name, description, properties):

    return {
        "type": "function",
        "name": name,
        "description": description,
        "strict": True,
        "parameters": {
            "type": "object",
            "properties": properties,
            "required": list(properties.keys()),
            "additionalProperties": False
        }
    }

CALCULATE_AGGREGATE_TOOL = define_tool(
    name="calculate_aggregate",

    description=(
        "Calculate an aggregate statistic for a column "
        "across the approved dataset. Use count to count "
        "non-missing values. Other operations require "
        "a numerical measurement column."
    ),

    properties={
        "column": COLUMN_SCHEMA,
        "operation": OPERATION_SCHEMA
    }
)

GROUP_BY_AGGREGATE_TOOL = define_tool(
    name="group_by_aggregate",

    description=(
        "Group records by a column and calculate an "
        "aggregate statistic for each group. Useful "
        "for comparing regions, products, departments "
        "or other categories."
    ),

    properties={
        "group_column": {
            "type": "string",
            "description": "Column used to group records."
        },

        "value_column": {
            "type": "string",
            "description": "Column to aggregate within each group."
        },

        "operation": OPERATION_SCHEMA
    }
)

COUNT_RECORDS_TOOL = define_tool(
    name="count_records",

    description=(
        "Count records satisfying a condition and "
        "calculate their percentage of the dataset. "
        "To count all records, set column, operator "
        "and value to null."
    ),

    properties={
        "column": {
            "type": ["string", "null"],
            "description": "Column to filter, or null."
        },

        "operator": {
            "type": ["string", "null"],
            "enum": sorted(ALLOWED_OPERATORS) + [None],
            "description": "Comparison operator, or null."
        },

        "value": VALUE_SCHEMA
    }
)

FILTERED_AGGREGATE_TOOL = define_tool(
    name="calculate_filtered_aggregate",

    description=(
        "Filter records using a single condition and "
        "calculate an aggregate statistic on the "
        "matching records."
    ),

    properties={
        "column": COLUMN_SCHEMA,

        "operation": OPERATION_SCHEMA,

        "filter_column": {
            "type": "string",
            "description": "Column used to filter records."
        },

        "filter_operator": OPERATOR_SCHEMA,

        "filter_value": VALUE_SCHEMA
    }
) 

TOP_CATEGORIES_TOOL = define_tool(
    name="get_top_categories",

    description=(
        "Return the most frequently occurring values "
        "in a categorical column, including their "
        "counts and percentages among non-missing values."
    ),

    properties={
        "column": COLUMN_SCHEMA,

        "n": {
            "type": "integer",
            "minimum": 1,
            "maximum": 50,
            "description": "Number of categories to return."
        }
    }
)

UNIQUE_VALUES_TOOL = define_tool(
    name="get_unique_values",

    description=(
        "Return distinct values from an approved column. "
        "Useful for discovering available categories "
        "before filtering or grouping records."
    ),

    properties={
        "column": COLUMN_SCHEMA,

        "limit": {
            "type": "integer",
            "minimum": 1,
            "maximum": 50,
            "description": "Maximum number of values to return."
        }
    }
)

ANALYTICAL_TOOLS = [
    CALCULATE_AGGREGATE_TOOL,
    GROUP_BY_AGGREGATE_TOOL,
    COUNT_RECORDS_TOOL,
    FILTERED_AGGREGATE_TOOL,
    TOP_CATEGORIES_TOOL,
    UNIQUE_VALUES_TOOL
]