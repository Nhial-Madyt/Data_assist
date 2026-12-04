import pandas as pd
import json

from services.analytical_tools import (
    calculate_aggregate,
    get_unique_values,
    get_top_categories,
    group_by_aggregate,
    filter_records,
    count_records,
    calculate_filtered_aggregate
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


print("TOTAL REVENUE")

print(json.dumps(
    calculate_aggregate(df, "Revenue", "sum"),
    indent=2
))


print("\nAVERAGE REVENUE")

print(json.dumps(
    calculate_aggregate(df, "Revenue", "mean"),
    indent=2
))


print("\nREVENUE BY REGION")

print(json.dumps(
    group_by_aggregate(
        df,
        "Region",
        "Revenue",
        "sum"
    ),
    indent=2
))

print("\nFILTERED RECORDS")

print(
    filter_records(
        df,
        "Revenue",
        "gt",
        5000
    )
)


print("\nCOUNT MATCHING RECORDS")

print(json.dumps(
    count_records(
        df,
        "Revenue",
        "gt",
        5000
    ),
    indent=2
))


print("\nTOTAL REVENUE IN CALGARY")

print(json.dumps(
    calculate_filtered_aggregate(
        df,
        "Revenue",
        "sum",
        "Region",
        "eq",
        "Calgary"
    ),
    indent=2
))


print("\nAVERAGE QUANTITY IN REGINA")

print(json.dumps(
    calculate_filtered_aggregate(
        df,
        "Quantity",
        "mean",
        "Region",
        "eq",
        "Regina"
    ),
    indent=2
))

print("\nTOP REGIONS")

print(json.dumps(
    get_top_categories(df, "Region", 3),
    indent=2
))


print("\nUNIQUE REGIONS")

print(json.dumps(
    get_unique_values(df, "Region"),
    indent=2
))


print("\nLIMITED UNIQUE REGIONS")

print(json.dumps(
    get_unique_values(df, "Region", 2),
    indent=2
))