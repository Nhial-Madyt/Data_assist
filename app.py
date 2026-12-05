import streamlit as st
import plotly.express as px
from services.data_loader import load_data
from services.data_validator import (
    detect_missing_values,
    detect_duplicates,
    calculate_completeness,
    get_data_types,
    generate_quality_summary
)
from services.context_builder import build_dataset_context
from services.data_cleaner import clean_dataset, detect_completely_empty_rows

from services.insights import generate_all_insights
from components.ai_cleaning_ui import render_ai_cleaning

from services.analytics import (
    get_numerical_summary,
    get_categorical_summary,
    get_numerical_columns,
    get_categorical_columns,
    create_bar_chart,
    create_histogram,
    create_pie_chart,
    create_scatter_plot,
    create_box_plot,
    detect_outliers,
    get_outlier_summary
)

from services.ai_service import ask_ai
from services.ai_service import ask_ai_with_tools

from services.privacy import (
    detect_sensitive_columns,
    create_ai_safe_dataset
)

from openai import (
    AuthenticationError,
    RateLimitError,
    APIConnectionError,
    APIError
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
      "Data Cleaning",
      "Analytics",
     "AI Assistant", 
     "Reports"]
)

if page == "Overview":

    st.title("DataAssist AI")

    st.caption(
        "Intelligent Data Integration, Cleaning "
        "and Analytics Platform"
    )

    if "dataset" not in st.session_state:

        st.info(
            "Welcome! Upload a CSV or Excel dataset "
            "from the Upload Data page to get started."
        )

        st.subheader("Platform Features")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### Data Quality")
            st.write(
                "Identify missing values, duplicate "
                "records and data quality issues."
            )

            st.markdown("### Data Cleaning")
            st.write(
                "Clean, transform and prepare datasets."
            )

        with col2:
            st.markdown("### Data Analytics")
            st.write(
                "Explore statistics, interactive charts "
                "and potential outliers."
            )

            st.markdown("### AI Assistant")
            st.write(
                "Ask questions and receive intelligent "
                "insights about your data. Coming soon."
            )

    else:

        st.subheader("Dataset Overview")

        dataset_options = ["Original Dataset"]

        if "cleaned_dataset" in st.session_state:
            dataset_options.append("Cleaned Dataset")

        selected_dataset = st.selectbox(
            "Select dataset",
            dataset_options,
            key="overview_dataset"
        )

        if selected_dataset == "Cleaned Dataset":
            df = st.session_state["cleaned_dataset"]
        else:
            df = st.session_state["dataset"]

        summary = generate_quality_summary(df)

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "Total Records",
                summary["total_rows"]
            )

        with col2:
            st.metric(
                "Total Columns",
                summary["total_columns"]
            )

        with col3:
            st.metric(
                "Missing Values",
                summary["missing_values"]
            )

        with col4:
            st.metric(
                "Duplicate Records",
                summary["duplicate_rows"]
            )

        st.subheader("Data Completeness")

        completeness = summary["completeness"]

        st.progress(completeness / 100)

        st.write(
            f"Dataset completeness: {completeness:.2f}%"
        )

        numerical_columns = get_numerical_columns(df)

        categorical_columns = get_categorical_columns(df)

        other_columns = (
            len(df.columns)
            - len(numerical_columns)
            - len(categorical_columns)
        )

        col1, col2 = st.columns(2)

        with col1:

            st.subheader("Column Types")

            fig = px.pie(
                names=[
                    "Numerical",
                    "Categorical",
                    "Other"
                ],
                values=[
                    len(numerical_columns),
                    len(categorical_columns),
                    other_columns
                ],
                hole=0.5
            )

            st.plotly_chart(
                fig,
                width="stretch"
            )

        with col2:

            st.subheader("Missing Values")

            missing_values = detect_missing_values(df)

            missing_values = missing_values[
                missing_values > 0
            ]

            if missing_values.empty:

                st.success("No missing values detected.")

            else:

                missing_df = (
                    missing_values
                    .rename_axis("Column")
                    .reset_index(name="Missing Values")
                )

                fig = px.bar(
                    missing_df,
                    x="Column",
                    y="Missing Values",
                    color="Column"
                )

                st.plotly_chart(
                    fig,
                    width="stretch"
                )

        st.divider()
        st.subheader("Key Insights")

        insights = generate_all_insights(df)

        for message in insights["quality"][:5]:
            st.write(f"- {message}")

        for message in insights["outliers"][:3]:
            st.warning(message)

        st.divider()
        st.subheader("Dataset Preview")

        st.dataframe(
            df.head(5),
            width="stretch"
        )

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
            st.dataframe(df.head(10), width="stretch") # Display the first 10 rows of the DataFrame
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

    st.caption(
        "Improve dataset quality using manual "
        "or AI-assisted cleaning."
    )

    if "dataset" not in st.session_state:

        st.warning("Please upload a dataset first.")

    else:

        df = st.session_state["dataset"]

        cleaning_mode = st.radio(
            "Select Cleaning Mode",
            [
                "Manual Cleaning",
                "AI-Assisted Cleaning"
            ],
            horizontal=True,
            key="cleaning_mode"
        )

        st.divider()

        # MANUAL CLEANING
       

        if cleaning_mode == "Manual Cleaning":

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

                    st.session_state["cleaned_dataset"] = (
                        cleaned_df
                    )

                    # Invalidate previous AI cleaning plans
                    st.session_state.pop(
                        "ai_cleaning_source", None
                    )

                    st.session_state.pop(
                        "ai_cleaning_result", None
                    )

                    # Invalidate previous AI conversations
                    st.session_state["ai_messages"] = []

                    st.session_state.pop(
                        "ai_source_df", None
                    )

                    st.success(
                        "Dataset cleaned successfully!"
                    )

                except ValueError as e:

                    st.error(
                        f"Error cleaning dataset: {e}"
                    )

       
        # AI-ASSISTED CLEANING
      
                # AI-ASSISTED CLEANING

        elif cleaning_mode == "AI-Assisted Cleaning":

            source_options = ["Original Dataset"]

            if "cleaned_dataset" in st.session_state:

                source_options.append("Cleaned Dataset")

            selected_source = st.selectbox(
                "Select Dataset to Clean",
                source_options,
                index=len(source_options) - 1,
                key="ai_cleaning_dataset_selector"
            )

            if selected_source == "Cleaned Dataset":

                source_df = st.session_state["cleaned_dataset"]

            else:

                source_df = st.session_state["dataset"]

            st.caption(
                f"Working dataset: {selected_source} | "
                f"{len(source_df)} records | "
                f"{len(source_df.columns)} columns"
            )

            render_ai_cleaning(
                source_df,
                selected_source
            )

        # SHARED CLEANING RESULTS

        if "cleaned_dataset" in st.session_state:

            cleaned_df = st.session_state["cleaned_dataset"]

            st.divider()

            st.subheader("Saved Cleaned Dataset")

            st.dataframe(
                cleaned_df.head(10),
                width='stretch'
            )

            st.subheader("Cleaning Results")

            before = generate_quality_summary(df)

            after = generate_quality_summary(cleaned_df)

            col1, col2, col3, col4 = st.columns(4)

            with col1:

                st.metric(
                    "Total Rows",
                    after["total_rows"],
                    after["total_rows"] - before["total_rows"],
                    delta_color="off"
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
                    f"{after['completeness']:.2f}%",
                    (
                        f"{after['completeness'] - before['completeness']:.2f} pp"
                    )
                )

            st.download_button(
                label="Download Cleaned Dataset",
                data=cleaned_df.to_csv(
                    index=False
                ).encode("utf-8"),
                file_name="cleaned_dataset.csv",
                mime="text/csv",
                key="download_saved_cleaned_dataset"
            )
elif page == "Analytics":
    st.title("Data Analytics")

    if "dataset" not in st.session_state:
        st.warning("Please upload a dataset first.")

    else:
        dataset_options = ["Original Dataset"]

        if "cleaned_dataset" in st.session_state:
            dataset_options.append("Cleaned Dataset")

        selected_dataset = st.selectbox(
            "Select dataset to analyze",
            dataset_options
        )

        if selected_dataset == "Cleaned Dataset":
            df = st.session_state["cleaned_dataset"]
        else:
            df = st.session_state["dataset"]

        st.subheader("Dataset Preview")
        st.dataframe(df.head(10))

        st.subheader("Numerical Summary")

        numerical_summary = get_numerical_summary(df)

        if numerical_summary.empty:
            st.info("No numerical columns found.")
        else:
            st.dataframe(numerical_summary)

        st.subheader("Categorical Summary")

        categorical_summary = get_categorical_summary(df)

        if categorical_summary.empty:
            st.info("No categorical columns found.")
        else:
            st.dataframe(categorical_summary)

        st.subheader("Data Visualization")
        numerical_column = get_numerical_columns(df)
        categorical_column = get_categorical_columns(df)
        chart_type = st.selectbox(
            "Select chart type",
            [
                "Bar Chart",
                "Histogram",
                "Pie Chart",
                "Scatter Plot",
                "Box Plot"
            ]
        )
        if chart_type == "Bar Chart":

            if not categorical_column or not numerical_column:
                st.warning(
                    "Bar charts require numerical and "
                    "categorical columns."
                )

            else:
                col1, col2 = st.columns(2)

                with col1:
                    x_column = st.selectbox(
                        "Select categorical column",
                        categorical_column
                    )

                with col2:
                    y_column = st.selectbox(
                        "Select numerical column",
                        numerical_column
                    )

                fig = create_bar_chart(df, x_column, y_column)

                st.plotly_chart(fig, width="stretch")

        elif chart_type == "Histogram":
            if not numerical_column:
                st.warning("Histograms require numerical columns.")

            else:
                column = st.selectbox(
                    "Select numerical column",
                    numerical_column
                ) # 

                bins = st.slider(
                    "Select number of bins",
                    min_value=5,
                    max_value=100,
                    value=20
                )

                fig = create_histogram(df, column, bins)

                st.plotly_chart(fig, width="stretch")
        elif chart_type == "Pie Chart":
            if not categorical_column:
                st.warning("Pie charts require categorical columns.")

            else:
                column = st.selectbox(
                    "Select categorical column",
                    categorical_column
                )

                fig = create_pie_chart(df, column)

                st.plotly_chart(fig,width= "stretch")
        elif chart_type == "Scatter Plot":
            if len(numerical_column) < 2:
                st.warning(
                    "Scatter plots require at least two numerical columns."
                )

            else:
                col1, col2 = st.columns(2)

                with col1:
                    x_column = st.selectbox(
                        "Select X-axis numerical column",
                        numerical_column
                    )

                with col2:
                    y_column = st.selectbox(
                        "Select Y-axis numerical column",
                        [col for col in numerical_column if col != x_column]
                    )

                fig = create_scatter_plot(df, x_column, y_column)

                st.plotly_chart(fig, width="stretch")
        elif chart_type == "Box Plot":
            if not numerical_column:
                st.warning("Box plots require numerical columns.")

            else:
                column = st.selectbox(
                    "Select numerical column",
                    numerical_column
                )

                fig = create_box_plot(df, column)

                st.plotly_chart(fig, width="stretch")
        st.divider()
        st.subheader("Outlier Detection")

        numerical_columns = get_numerical_columns(df)

        if not numerical_columns:
            st.info("No numerical columns available.")

        else:
            selected_column = st.selectbox(
            "Select column for outlier detection",
            numerical_columns
        )

        multiplier = st.slider(
            "IQR Multiplier",
            min_value=0.5,
            max_value=3.0,
            value=1.5,
            step=0.5
        )

        try:
            outliers = detect_outliers(
                df, selected_column, multiplier
            )

            summary = get_outlier_summary(
                df, selected_column, multiplier
            )

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric(
                    "Total Values",
                    summary["total_values"]
                )

            with col2:
                st.metric(
                    "Detected Outliers",
                    summary["outlier_count"]
                )

            with col3:
                st.metric(
                    "Outlier Percentage",
                    f"{summary['outlier_percentage']}%"
                )

            col4, col5, col6 = st.columns(3)

            with col4:
                st.metric(
                    "Lower Bound",
                    summary["lower_bound"]
                )

            with col5:
                st.metric(
                    "Upper Bound",
                    summary["upper_bound"]
                )

            with col6:
                st.metric("IQR", summary["iqr"])

            if summary["iqr"] == 0:
                st.info(
                    "The IQR is zero. Interpret detected "
                    "outliers carefully."
                )

            if outliers.empty:
                st.success("No outliers detected.")

            else:
                st.warning(
                    f"Found {len(outliers)} potential outliers."
                )

                st.dataframe(outliers)

                st.download_button(
                    label="Download Outlier Records",
                    data=outliers.to_csv(index=False),
                    file_name="outliers.csv",
                    mime="text/csv"
                )

        except ValueError as e:
            st.error(str(e))

        st.divider()
        st.divider()
    st.subheader("Automatic Data Insights")

    if st.button("Generate Insights"):

        st.session_state["insights"] = generate_all_insights(df)
        st.session_state["insights_source"] = df.copy()

    if (
    "insights" in st.session_state
    and st.session_state["insights_source"].equals(df)
    ):

        insights = st.session_state["insights"]

        for category, messages in insights.items():

            with st.expander(
                category.capitalize() + " Insights",
                expanded=True
            ):

                if not messages:
                    st.info("No insights to report.")

                else:
                    for message in messages:
                        st.write(f"- {message}")

       
elif page == "AI Assistant":

    st.title("AI Data Assistant")

    st.caption(
        "Ask questions and discover insights "
        "using AI-powered analytical tools."
    )

    if "dataset" not in st.session_state:

        st.warning("Please upload a dataset first.")

    else:

        dataset_options = ["Original Dataset"]

        if "cleaned_dataset" in st.session_state:

            dataset_options.append("Cleaned Dataset")

        selected_dataset = st.selectbox(
            "Select dataset",
            dataset_options,
            key="ai_dataset"
        )

        if selected_dataset == "Cleaned Dataset":

            df = st.session_state["cleaned_dataset"]

        else:

            df = st.session_state["dataset"]

        st.caption(
            f"{len(df):,} records | "
            f"{len(df.columns)} columns"

        )
        dataset_changed = (
            "ai_source_df" not in st.session_state
            or "ai_source_name" not in st.session_state
            or st.session_state["ai_source_name"]
                != selected_dataset
            or not st.session_state["ai_source_df"].equals(df)
        )

        if dataset_changed:

            st.session_state["ai_source_df"] = df.copy()

            st.session_state["ai_source_name"] = (
                selected_dataset
            )

            st.session_state["ai_messages"] = []

            st.session_state["ai_approved_columns"] = []

            st.session_state["ai_consent"] = False

            st.session_state["ai_previous_columns"] = []

        st.subheader("Data Privacy Controls")

        if not df.columns.is_unique:

            st.error(
                "Resolve duplicate column names "
                "before using the AI Assistant."
            )

            st.stop()

        sensitive_columns = detect_sensitive_columns(df)

        eligible_columns = [
            column
            for column in df.columns
            if column not in sensitive_columns
        ]

        if sensitive_columns:

            st.warning(
                "Potentially sensitive columns excluded: "
                + ", ".join(map(str, sensitive_columns))
            )

        approved_columns = st.multiselect(
            "Select columns available for AI analysis",
            options=eligible_columns,
            key="ai_approved_columns",
            help=(
                "Only selected columns will be "
                "available to the AI analytical engine."
            )
        )

        if approved_columns != st.session_state.get(
            "ai_previous_columns", []
        ):

            st.session_state["ai_messages"] = []

            st.session_state["ai_consent"] = False

            st.session_state["ai_previous_columns"] = (
                approved_columns.copy()
            )

        if not approved_columns:

            st.info(
                "Select at least one column "
                "to enable AI analysis."
            )

            st.stop()

        excluded_columns = [
            column
            for column in df.columns
            if column not in approved_columns
        ]

        approved_df = create_ai_safe_dataset(
            df,
            excluded_columns=excluded_columns
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Original Columns",
            len(df.columns)
        )

        col2.metric(
            "Approved Columns",
            len(approved_df.columns)
        )

        col3.metric(
            "Excluded Columns",
            len(df.columns) - len(approved_df.columns)
        )

        context = build_dataset_context(
            approved_df
        )

        with st.expander("Preview AI Dataset Context"):

            st.code(
                context,
                language="json"
            )

            st.info(
            "Dataset summaries, analytical results, "
            "your questions and recent conversation "
            "history will be sent to the OpenAI API. "
            "Selected columns may contain confidential "
            "information that automatic detection misses."
        )

        consent = st.checkbox(
            "I approve sharing information from "
            "the selected columns with the AI service.",
            key="ai_consent"
        )

        if not consent:

            st.session_state["ai_messages"] = []

        st.divider()

        if "ai_messages" not in st.session_state:

            st.session_state["ai_messages"] = []

        if st.button("Clear Conversation"):

            st.session_state["ai_messages"] = []

        for message in st.session_state["ai_messages"]:

            with st.chat_message(message["role"]):

                st.markdown(message["content"])

        question = st.chat_input(
            "Ask a question about your dataset...",
            disabled=not consent,
            max_chars=2000
        )

        if question and question.strip() and consent:

            with st.chat_message("user"):

                st.markdown(question)

            try:

                with st.chat_message("assistant"):

                    with st.spinner(
                        "Analyzing your dataset..."
                    ):

                        answer = ask_ai_with_tools(
                            question,
                            approved_df,
                            st.session_state["ai_messages"]
                        )

                    st.markdown(answer)

                st.session_state["ai_messages"].extend([
                    {
                        "role": "user",
                        "content": question
                    },
                    {
                        "role": "assistant",
                        "content": answer
                    }
                ])

            except AuthenticationError:

                st.error("Invalid API credentials.")

            except RateLimitError:

                st.error(
                    "API rate limit or quota exceeded."
                )

            except APIConnectionError:

                st.error(
                    "Unable to connect to the AI service."
                )

            except APIError:

                st.error(
                    "The AI service encountered an error."
                )

            except ValueError as e:

                st.error(str(e))

elif page == "Reports":
    st.title("Generate Reports")
    