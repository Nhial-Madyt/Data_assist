from services.data_cleaner import clean_dataset


ALLOWED_MISSING_STRATEGIES = {
    "keep",
    "drop",
    "mean",
    "median"
}


DEFAULT_CLEANING_CONFIG = {
    "drop_duplicates": False,
    "missing_strategy": "keep",
    "standardize_columns": False,
    "drop_empty_columns": False,
    "drop_empty_rows": False,
    "fill_category": False,
    "constant_value": "Unknown"
}

def validate_cleaning_config(config):

    if not isinstance(config, dict):

        raise ValueError(
            "Cleaning configuration must be a dictionary."
        )

    unknown_parameters = (
        set(config) - set(DEFAULT_CLEANING_CONFIG)
    )

    if unknown_parameters:

        raise ValueError(
            "Unsupported cleaning parameters: "
            + ", ".join(sorted(map(str, unknown_parameters)))
        )

    validated_config = DEFAULT_CLEANING_CONFIG.copy()

    validated_config.update(config)

    boolean_parameters = [
        "drop_duplicates",
        "standardize_columns",
        "drop_empty_columns",
        "drop_empty_rows",
        "fill_category"
    ]

    for parameter in boolean_parameters:

        if not isinstance(
            validated_config[parameter],
            bool
        ):

            raise ValueError(
                f"'{parameter}' must be a boolean."
            )

    strategy = validated_config["missing_strategy"]

    if (
        not isinstance(strategy, str)
        or strategy not in ALLOWED_MISSING_STRATEGIES
    ):

        raise ValueError(
            "Unsupported missing value strategy."
        )

    constant_value = validated_config["constant_value"]

    if not isinstance(constant_value, str):

        raise ValueError(
            "Constant value must be a string."
        )

    if not constant_value.strip():

        raise ValueError(
            "Constant value cannot be empty."
        )

    if len(constant_value) > 100:

        raise ValueError(
            "Constant value cannot exceed 100 characters."
        )

    return validated_config

def describe_cleaning_config(config):

    config = validate_cleaning_config(config)

    operations = []

    if config["drop_empty_columns"]:

        operations.append(
            "Remove completely empty columns."
        )

    if config["drop_empty_rows"]:

        operations.append(
            "Remove completely empty rows."
        )

    if config["drop_duplicates"]:

        operations.append(
            "Remove duplicate records."
        )

    strategy = config["missing_strategy"]

    if strategy == "drop":

        operations.append(
            "Remove records containing missing values."
        )

    elif strategy == "mean":

        operations.append(
            "Fill missing numerical values "
            "using column means."
        )

    elif strategy == "median":

        operations.append(
            "Fill missing numerical values "
            "using column medians."
        )

    if config["fill_category"]:

        operations.append(
            "Fill missing categorical values with "
            f"'{config['constant_value']}'."
        )

    if config["standardize_columns"]:

        operations.append(
            "Standardize column names."
        )

    if not operations:

        operations.append(
            "No cleaning operations selected."
        )

    return operations

def apply_cleaning_config(df, config):

    validated_config = validate_cleaning_config(
        config
    )

    cleaned_df = clean_dataset(
        df,
        **validated_config
    )

    return cleaned_df