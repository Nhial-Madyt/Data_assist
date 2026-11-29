import streamlit as st
from services.data_loader import load_data
from services.data_validator import (
    detect_missing_values,
    detect_duplicates,
    calculate_completeness,
    get_data_types,
    generate_quality_summary
)
from services.data_cleaner import clean_dataset, detect_completely_empty_rows
st.set_page_config(
    page_title="My Streamlit App",
    page_icon=":rocket:",
    layout="wide",
)

st.sidebar.title("Data Assistant AI")
page  = st.sidebar.radio(
    "Navigation",
    ["Overview",
      "Upload Data", 
      "Data Quality",
      "Data Cleaning",
      "Analytics",
     "AI Assistant", 
     "Reports"]
)

if page == "Overview":
    st.title("Welcome to Data Assistant AI")
    st.write(
        "An intelligent platform for data integration,"
        "data quality management, and AI-powered analytics."
    )

    col1, col2, col3 = st.columns(3)
    with col1:
        st.subheader("Data Integration ")
        st.write("Upload and explore structured datasets")

    with col2:
        st.subheader("Data Quality")
        st.write("Assess and improve the quality of your data")

    with col3:
        st.subheader("AI Analytics")
        st.write("Generate intelligent insights and reports from data")

elif page == "Upload Data":
    st.title("Upload Your Data")
    uploaded_file = st.file_uploader("Choose a CSV or Excel file", type=["csv", "xlsx"])
    if uploaded_file is not None:
        try:
            df = load_data(uploaded_file)  # Load the data using the load_data function
            st.session_state['dataset'] = df  # Store the DataFrame in session state
            st.session_state.pop("cleaned_dataset", None)  # Remove cleaned dataset if it exists
            st.success("Data loaded successfully!")
            st.subheader("Dataset Preview")
            st.dataframe(df.head(10)) # Display the first 10 rows of the DataFrame
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Total Rows", df.shape[0])
            with col2:
                st.metric("Total Columns", df.shape[1])
        except ValueError as e:
            st.error(f"Error loading data: {e}")
elif page == "Data Quality":
    st.title("Data Quality Assessment")
    if 'dataset' not in st.session_state:
        st.warning("Please upload a dataset first.")
    else:
        df = st.session_state['dataset']
        quality_summary = generate_quality_summary(df)

        col1, col2,col3,col4 =st.columns(4)
        with col1:
            st.metric("Total Rows", quality_summary["total_rows"])
        with col2:
            st.metric("Total Columns", quality_summary["total_columns"])
        with col3:
            st.metric("Missing Values", quality_summary["missing_values"])
        with col4:
            st.metric("Duplicate Rows", quality_summary["duplicate_rows"])

        # Display completeness
        st.subheader("Data Completeness")
        completeness = quality_summary["completeness"]
        st.metric("Completeness", f"{completeness}%")
        st.progress(completeness / 100)
        #missing valuee
        st.subheader("Missing Values")
        missing_values = detect_missing_values(df)
        st.dataframe(missing_values.to_frame(name="Missing Values Count"))
        st.bar_chart(missing_values)
        #duplicates
        st.subheader("Duplicate Rows")
        duplicates = detect_duplicates(df)
        if duplicates.empty:
            st.success("No duplicate rows found.")
        else:
            st.warning(f"Found {len(duplicates)} duplicate rows.")
            st.dataframe(duplicates)

        # Display data types
        st.subheader("Data Types")
        st.dataframe(get_data_types(df).to_frame(name="Data Type"))


        empty_rows = detect_completely_empty_rows(df)

        if not empty_rows.empty:
            st.warning(f"Found {len(empty_rows)} completely empty rows.")
            st.dataframe(empty_rows)



elif page == "Data Cleaning":
    st.title("Data Cleaning")

    if "dataset" not in st.session_state:
        st.warning("Please upload a dataset first.")

    else:
        df = st.session_state["dataset"]

        st.subheader("Original Dataset")
        st.dataframe(df.head(10))

        st.subheader("Cleaning Options")

        drop_duplicates = st.checkbox(
            "Remove duplicate records"
        )

        standardize_columns = st.checkbox(
            "Standardize column names"
        )
    
        drop_empty_columns = st.checkbox(
            "Remove empty columns"
        )

        drop_empty_rows = st.checkbox(
            "Remove completely empty rows"
        )

        missing_strategy = st.selectbox(
        "Handle missing values",
        ["keep", "drop", "mean", "median"],
        format_func=lambda option: {
            "keep": "Keep missing values",
            "drop": "Remove rows with missing values",
            "mean": "Fill numeric values with mean",
            "median": "Fill numeric values with median"
        }[option]
        )

        fill_category = st.checkbox(
        "Fill missing categorical values"
        )

        const_value = "Unknown"

        if fill_category:
            const_value = st.text_input(
            "Enter replacement value",
            value="Unknown"
        )
            
            
    if st.button("Apply Cleaning"):
        try:
            cleaned_df = clean_dataset(
                df,
                drop_duplicates=drop_duplicates,
                missing_strategy=missing_strategy,
                standardize_columns=standardize_columns,
                drop_empty_columns=drop_empty_columns,
                drop_empty_rows=drop_empty_rows,
                fill_category=fill_category,
                constant_value=const_value
            )

            st.session_state["cleaned_dataset"] = cleaned_df
            st.success("Dataset cleaned successfully!")

        except ValueError as e:
            st.session_state.pop("cleaned_dataset", None)
            st.error(f"Error cleaning dataset: {e}")

    if "cleaned_dataset" in st.session_state:

            cleaned_df = st.session_state["cleaned_dataset"]

            st.subheader("Cleaned Dataset")
            st.dataframe(cleaned_df.head(10))
            st.subheader("Cleaning Results")

            before = generate_quality_summary(df)
            after = generate_quality_summary(cleaned_df)

            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric(
                    "Total Rows",
                    after["total_rows"],
                    after["total_rows"] - before["total_rows"]
                )

            with col2:
                st.metric(
                    "Missing Values",
                    after["missing_values"],
                    after["missing_values"] - before["missing_values"],
                    delta_color="inverse"
                )

            with col3:
                st.metric(
                    "Duplicate Rows",
                    after["duplicate_rows"],
                    after["duplicate_rows"] - before["duplicate_rows"],
                    delta_color="inverse"
                )

            with col4:
                st.metric(
                    "Completeness",
                    f"{after['completeness']}%",
                    f"{after['completeness'] - before['completeness']:.2f} pp"
                )
            st.download_button(
                label="Download Cleaned Dataset",
                data=cleaned_df.to_csv(index=False),
                file_name="cleaned_dataset.csv",
                mime="text/csv"
            )
elif page == "Analytics":
    st.title("AI-Powered Analytics")
elif page == "AI Assistant":
    st.title("AI Assistant")
elif page == "Reports":
    st.title("Generate Reports")
    