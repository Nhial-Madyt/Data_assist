import pandas as pd


def load_data(uploaded_file):

    if uploaded_file is None:
        raise ValueError("No file was uploaded.")

    file_name = uploaded_file.name.lower()

    if file_name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)

    elif file_name.endswith(".xlsx"):
        df = pd.read_excel(uploaded_file)

    else:
        raise ValueError("Unsupported file format.")

    if df.empty:
        raise ValueError("The dataset is empty.")

    return df




