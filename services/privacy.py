import re

from services.analytics import get_identifier_columns


SENSITIVE_KEYWORDS = {
    "name",
    "email",
    "phone",
    "address",
    "password",
    "secret",
    "token",
    "api_key",
    "credit_card",
    "card_number",
    "bank_account",
    "account_number",
    "sin",
    "ssn",
    "passport",
    "date_of_birth",
    "dob",
    "salary",
    "medical",
    "health",
    "diagnosis"
}

def normalize_column_name(column):

    name = str(column).strip()

    name = re.sub(
        r"([a-z0-9])([A-Z])",
        r"\1_\2",
        name
    )

    name = name.lower()

    name = re.sub(
        r"[^a-z0-9]+",
        "_",
        name
    )

    return name.strip("_")

def detect_sensitive_columns(df):

    sensitive_columns = []

    identifiers = get_identifier_columns(df)

    for column in df.columns:

        normalized = normalize_column_name(column)

        if column in identifiers:

            sensitive_columns.append(column)

            continue

        for keyword in SENSITIVE_KEYWORDS:

            pattern = (
                rf"(^|_){re.escape(keyword)}($|_)"
            )

            if re.search(pattern, normalized):

                sensitive_columns.append(column)

                break

    return sensitive_columns

def create_ai_safe_dataset(
    df,
    excluded_columns=None
):

    if excluded_columns is None:
        excluded_columns = []

    if not df.columns.is_unique:
        raise ValueError(
            "Duplicate column names must be resolved first."
        )

    for column in excluded_columns:

        if column not in df.columns:

            raise ValueError(
                f"Column '{column}' does not exist."
            )

    sensitive_columns = detect_sensitive_columns(df)

    blocked_columns = set(
        sensitive_columns + list(excluded_columns)
    )

    allowed_columns = [
        column
        for column in df.columns
        if column not in blocked_columns
    ]

    if not allowed_columns:

        raise ValueError(
            "No columns are available for AI analysis."
        )

    return df[allowed_columns].copy()

def generate_privacy_summary(
    df,
    excluded_columns=None
):

    if excluded_columns is None:
        excluded_columns = []

    sensitive_columns = detect_sensitive_columns(df)

    safe_df = create_ai_safe_dataset(
        df,
        excluded_columns
    )

    blocked_columns = [
        column
        for column in df.columns
        if column not in safe_df.columns
    ]

    return {
        "original_columns": len(df.columns),
        "allowed_columns": len(safe_df.columns),
        "blocked_columns": blocked_columns,
        "detected_sensitive_columns": sensitive_columns,
        "manually_excluded_columns": list(
            excluded_columns
        ),
        "available_columns": safe_df.columns.tolist()
    }

