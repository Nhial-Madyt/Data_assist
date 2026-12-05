import streamlit as st

from openai import (
    AuthenticationError,
    RateLimitError,
    APIConnectionError,
    APIError
)

from services.cleaning_planner import (
    generate_ai_cleaning_preview
)

def initialize_cleaning_state(df, source_name):

    dataset_changed = (
        "ai_cleaning_source" not in st.session_state

        or "ai_cleaning_source_name" not in st.session_state

        or st.session_state["ai_cleaning_source_name"]
        != source_name

        or not st.session_state[
            "ai_cleaning_source"
        ].equals(df)
    )

    if dataset_changed:

        st.session_state["ai_cleaning_source"] = (
            df.copy(deep=True)
        )

        st.session_state["ai_cleaning_source_name"] = (
            source_name
        )

        st.session_state["ai_cleaning_result"] = None

        st.session_state["ai_cleaning_request"] = ""

        st.session_state["ai_cleaning_consent"] = False

        st.session_state["ai_cleaning_approved"] = False

        st.session_state["ai_cleaning_applied"] = False


def invalidate_cleaning_plan():

    st.session_state["ai_cleaning_result"] = None

    st.session_state["ai_cleaning_consent"] = False

    st.session_state["ai_cleaning_approved"] = False

    st.session_state["ai_cleaning_applied"] = False


def render_cleaning_impact(impact):

    st.subheader("Cleaning Impact")

    before = impact["before"]

    after = impact["after"]

    col1, col2 = st.columns(2)

    col1.metric(
        "Total Records",
        after["total_rows"],
        delta=(
            after["total_rows"]
            - before["total_rows"]
        ),
        delta_color="off"
    )

    col2.metric(
        "Total Columns",
        after["total_columns"],
        delta=(
            after["total_columns"]
            - before["total_columns"]
        ),
        delta_color="off"
    )

    col3, col4 = st.columns(2)

    col3.metric(
        "Missing Values",
        after["missing_values"],
        delta=(
            after["missing_values"]
            - before["missing_values"]
        ),
        delta_color="inverse"
    )

    col4.metric(
        "Duplicate Records",
        after["duplicate_rows"],
        delta=(
            after["duplicate_rows"]
            - before["duplicate_rows"]
        ),
        delta_color="inverse"
    )

    st.metric(
        "Data Completeness",
        f"{after['completeness']:.2f}%",
        delta=(
            f"{impact['completeness_improvement']:.2f} pp"
        )
    )

    st.write("Record Retention")

    retention = max(
        0.0,
        min(
            1.0,
            1 - impact["row_loss_percentage"] / 100
        )
    )

    st.progress(retention)

    st.caption(
        f"{impact['rows_removed']} records removed "
        f"({impact['row_loss_percentage']}%)."
    )



def render_column_changes(column_changes):

    removed = column_changes["removed_columns"]

    renamed = column_changes["renamed_columns"]

    if not removed and not renamed:

        return

    with st.expander("Column Changes"):

        if removed:

            st.write("**Removed Columns**")

            for column in removed:

                st.write(f"- {column}")

        if renamed:

            st.write("**Renamed Columns**")

            st.dataframe(
                renamed,
                hide_index=True,
                use_container_width=True
            )



def render_cleaning_warnings(warnings):

    if not warnings:

        return

    st.subheader("Cleaning Warnings")

    for warning in warnings:

        severity = warning["severity"]

        message = warning["message"]

        if severity == "high":

            st.error(message)

        elif severity == "moderate":

            st.warning(message)

        else:

            st.info(message)



def render_ai_cleaning(df, source_name):

    initialize_cleaning_state(df, source_name)
    error = st.session_state.pop(
        "ai_cleaning_error", None
    )

    if error:

        st.error(error)

    if st.session_state.pop("ai_cleaning_success", False):

        st.success(
            "Cleaning completed successfully!"
            "you now request a new cleaning plan."
        )

    st.subheader("AI Cleaning Assistant")

    st.caption(
        "Describe your cleaning requirements "
        "and review the proposed changes."
    )

    if df.empty:

        st.warning("The dataset is empty.")

        return

    if not df.columns.is_unique:

        st.error(
            "Resolve duplicate column names first."
        )

        return

    with st.expander("Supported Cleaning Operations"):

        st.markdown("""
        - Remove duplicate records.
        - Remove completely empty columns.
        - Remove completely empty rows.
        - Remove records containing missing values.
        - Fill missing numerical values using mean.
        - Fill missing numerical values using median.
        - Fill missing categorical values using a constant.
        - Standardize column names.
        """)
    
    request = st.text_area(
        "How would you like to clean your dataset?",
        placeholder=(
            "Example: Remove duplicates, fill missing "
            "numerical values using median, and "
            "standardize column names."
        ),
        height=150,
        max_chars=2000,
        key="ai_cleaning_request",
        on_change=invalidate_cleaning_plan
    )

    st.info(
        "Only your cleaning request is sent to the "
        "AI service. Dataset processing occurs locally. "
        "Do not include confidential information "
        "in your request."
    )

    consent = st.checkbox(
        "I approve sending my cleaning request "
        "to the AI service.",
        key="ai_cleaning_consent"
    )

    if st.button(
        "Generate Cleaning Plan",
        disabled=not request.strip() or not consent,
        key="generate_ai_cleaning_plan",
        type="primary"
    ):

        st.session_state["ai_cleaning_result"] = None

        st.session_state["ai_cleaning_approved"] = False

        st.session_state["ai_cleaning_applied"] = False

        try:

            with st.spinner(
                "Generating your cleaning plan..."
            ):

                result = generate_ai_cleaning_preview(
                    df,
                    request
                )

            st.session_state[
                "ai_cleaning_result"
            ] = result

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
        if not consent:

            return

    result = st.session_state.get(
        "ai_cleaning_result"
    )

    if result is None:

        return

    plan = result["plan"]

    preview = result["preview"]

    st.divider()

    st.subheader("Proposed Cleaning Plan")

    st.write(plan["explanation"])
    if plan["status"] == "needs_clarification":

        st.warning(
            "Your cleaning request needs clarification."
        )

        st.write(plan["clarification_question"])

        st.info(
            "Update your cleaning request above "
            "and generate a new plan."
        )

        return


    if plan["status"] == "unsupported":

        st.warning(
            "Some requested cleaning operations "
            "are not currently supported."
        )

        for operation in plan["unsupported_requests"]:

            st.write(f"- {operation}")

        st.info(
            "Modify your request using the "
            "supported cleaning operations."
        )

        return


    if plan["status"] != "ready" or preview is None:

        st.error(
            "A valid cleaning preview is unavailable."
        )

        return

    for operation in preview["operations"]:

        st.write(f"- {operation}")

    with st.expander("Generated Cleaning Configuration"):

        st.json(preview["config"])


        render_cleaning_impact(
        preview["impact"]
    )

    render_column_changes(
        preview["column_changes"]
    )

    render_cleaning_warnings(
        preview["warnings"]
    )

    st.subheader("Dataset Comparison")

    original_tab, cleaned_tab = st.tabs([
        "Original Dataset",
        "Proposed Cleaned Dataset"
    ])

    with original_tab:

        st.dataframe(
            df.head(100),
            width='stretch'
        )

    with cleaned_tab:

        st.dataframe(
            preview["cleaned_dataset"].head(100),
            width='stretch'
        )

    st.caption(
        "Displaying up to 100 records from each dataset."
    )

    st.divider()

    if st.session_state.get("ai_cleaning_applied"):

        st.success(
            "The approved cleaned dataset has been saved."
        )

        return

        st.divider()

    if not preview["has_changes"]:

        st.info(
            "The proposed cleaning operations "
            "do not change the dataset."
        )

        return

    st.subheader("Review and Approve")

    st.warning(
        "Applying this plan will update the saved "
        "cleaned dataset. The original uploaded "
        "dataset will remain unchanged."
    )

    approved = st.checkbox(
        "I have reviewed the cleaning operations, "
        "warnings and proposed dataset.",
        key="ai_cleaning_approved"
    )

    col1, col2 = st.columns(2)

    with col1:

        st.button(
            "Approve and Apply",
            type="primary",
            disabled=not approved or not consent,
            key="apply_ai_cleaning",
            on_click=apply_ai_cleaning_plan
        )

    with col2:

        st.button(
            "Reject Plan",
            key="reject_ai_cleaning",
            on_click=reject_ai_cleaning_plan
        )

def apply_ai_cleaning_plan():

    result = st.session_state.get(
        "ai_cleaning_result"
    )

    if result is None:
        return

    plan = result["plan"]

    preview = result["preview"]

    if plan["status"] != "ready" or preview is None:
        return

    if not st.session_state.get(
        "ai_cleaning_approved", False
    ):
        return

    if not st.session_state.get(
        "ai_cleaning_consent", False
    ):
        return

    if not preview["has_changes"]:
        return

    source_name = st.session_state[
        "ai_cleaning_source_name"
    ]

    source = st.session_state[
        "ai_cleaning_source"
    ]

    if source_name == "Cleaned Dataset":

        current_df = st.session_state.get(
            "cleaned_dataset"
        )

    else:

        current_df = st.session_state.get(
            "dataset"
        )

    if (
        current_df is None
        or not source.equals(current_df)
    ):

        st.session_state["ai_cleaning_error"] = (
            "The working dataset has changed. "
            "Please generate a new cleaning plan."
        )

        st.session_state["ai_cleaning_result"] = None

        st.session_state["ai_cleaning_approved"] = False

        return

    # Save the exact dataset that the user reviewed.

    cleaned_df = preview[
        "cleaned_dataset"
    ].copy(deep=True)

    st.session_state["cleaned_dataset"] = cleaned_df

    # Automatically continue from the cleaned dataset.

    st.session_state[
        "ai_cleaning_dataset_selector"
    ] = "Cleaned Dataset"

    st.session_state["ai_cleaning_source"] = (
        cleaned_df.copy(deep=True)
    )

    st.session_state["ai_cleaning_source_name"] = (
        "Cleaned Dataset"
    )

    # Reset the cleaning interface.

    st.session_state["ai_cleaning_request"] = ""

    st.session_state["ai_cleaning_result"] = None

    st.session_state["ai_cleaning_approved"] = False

    st.session_state["ai_cleaning_consent"] = False

    st.session_state["ai_cleaning_applied"] = False

    st.session_state["ai_cleaning_success"] = True

    # Invalidate previous analytical conversations.

    st.session_state["ai_messages"] = []

    st.session_state.pop("ai_source_df", None)


def reject_ai_cleaning_plan():

    st.session_state["ai_cleaning_result"] = None

    st.session_state["ai_cleaning_approved"] = False

    st.session_state["ai_cleaning_applied"] = False