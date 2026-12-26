
import pandas as pd

# Required columns in our dataset
REQUIRED_COLUMNS = [
    "influencer_id",
    "name",
    "niche",
    "location",
    "platform",
    "followers",
    "engagement_rate",
    "average_views",
    "price"
]


def load_influencers(file_path):
    """
    Load influencer data from a CSV file.
    """

    try:
        df = pd.read_csv(file_path)
        print("Influencer dataset loaded successfully!")

        return df

    except FileNotFoundError:
        raise FileNotFoundError(
            f"Dataset not found: {file_path}"
        )


def clean_influencers(df):
    """
    Clean influencer data before ML processing.
    """

    # Check required columns
    missing_columns = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    df = df[REQUIRED_COLUMNS].copy()

    # Remove duplicate influencer IDs
    df = df.drop_duplicates(
        subset=["influencer_id"]
    )

    # Convert numerical columns
    numeric_columns = [
        "followers",
        "engagement_rate",
        "average_views",
        "price"
    ]

    for col in numeric_columns:
        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

        df[col] = df[col].fillna(
            df[col].median()
        )

    # Fill missing text values
    text_columns = [
        "name",
        "niche",
        "location",
        "platform"
    ]

    for col in text_columns:
        df[col] = df[col].fillna("Unknown")

        df[col] = (
            df[col]
            .astype(str)
            .str.strip()
            .str.title()
        )

    # Remove invalid numerical records
    df = df[
        (df["followers"] >= 0) &
        (df["engagement_rate"] >= 0) &
        (df["average_views"] >= 0) &
        (df["price"] >= 0)
    ]

    df = df.reset_index(drop=True)

    return df


def preprocess_dataset(file_path):
    """
    Complete preprocessing pipeline.
    """

    df = load_influencers(file_path)

    clean_df = clean_influencers(df)

    print("Data preprocessing completed!")
    print("Total influencers:", len(clean_df))

    return clean_df
