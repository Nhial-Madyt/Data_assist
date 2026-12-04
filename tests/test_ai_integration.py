import pandas as pd

from services.ai_service import ask_ai_with_tools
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

print("Available columns:")
print(approved_df.columns.tolist())


question = (
    "What is the total revenue generated in Calgary? "
    "Use an analytical tool to calculate the answer."
)

answer = ask_ai_with_tools(
    question,
    approved_df
)

print("\nQUESTION:")
print(question)

print("\nAI RESPONSE:")
print(answer)