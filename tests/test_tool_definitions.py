import json
import inspect

from services.tool_definitions import ANALYTICAL_TOOLS
from services.tool_dispatcher import TOOL_REGISTRY


print("\nREGISTERED TOOLS")

for tool in ANALYTICAL_TOOLS:

    print(tool["name"])

    assert tool["name"] in TOOL_REGISTRY
    assert tool["type"] == "function"
    assert tool["strict"] is True


print("\nVALIDATING PARAMETERS")

for tool in ANALYTICAL_TOOLS:

    parameters = tool["parameters"]

    assert parameters["type"] == "object"

    assert parameters["additionalProperties"] is False

    assert set(parameters["required"]) == set(
        parameters["properties"]
    )

    assert "df" not in parameters["properties"]


print("\nVALIDATING FUNCTION SIGNATURES")

for tool in ANALYTICAL_TOOLS:

    function = TOOL_REGISTRY[tool["name"]]

    function_parameters = set(
        inspect.signature(function).parameters
    )

    function_parameters.discard("df")

    schema_parameters = set(
        tool["parameters"]["properties"]
    )

    assert function_parameters == schema_parameters


print("\nVALIDATING REGISTRY COVERAGE")

tool_names = [
    tool["name"]
    for tool in ANALYTICAL_TOOLS
]

assert len(tool_names) == len(set(tool_names))

assert set(tool_names) == set(TOOL_REGISTRY)


print("\nVALIDATING JSON SERIALIZATION")

json.dumps(ANALYTICAL_TOOLS, allow_nan=False)


print("\nALL TOOL DEFINITION TESTS PASSED")