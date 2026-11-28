import streamlit as st
from services.data_loader import load_data
from services.data_validator import (
    detect_missing_values,
    detect_duplicates,
    calculate_completeness,
    get_data_types,
    generate_quality_summary
)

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
        st.metric("Completeness (%)", f"{completeness}%")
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
elif page == "Analytics":
    st.title("AI-Powered Analytics")
elif page == "AI Assistant":
    st.title("AI Assistant")
elif page == "Reports":
    st.title("Generate Reports")
    