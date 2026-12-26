
import pandas as pd

DATASET_PATH = "ml/datasets/campaigns.csv"

REQUIRED_COLUMNS = [
    "campaign_id",
    "budget",
    "influencer_count",
    "avg_followers",
    "avg_engagement",
    "duration_days",
    "niche",
    "actual_engagement"
]


def load_campaign_data():

    try:
        df = pd.read_csv(DATASET_PATH)
        print("Campaign dataset loaded successfully!")

        return df

    except FileNotFoundError:
        raise FileNotFoundError(
            f"Dataset not found: {DATASET_PATH}"
        )


def clean_campaign_data(df):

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

    # Remove duplicate campaign IDs
    df = df.drop_duplicates(
        subset=["campaign_id"]
    )

    # Convert numerical columns
    numerical_columns = [
        "budget",
        "influencer_count",
        "avg_followers",
        "avg_engagement",
        "duration_days",
        "actual_engagement"
    ]

    for col in numerical_columns:

        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

        df[col] = df[col].fillna(
            df[col].median()
        )

    # Clean niche values
    df["niche"] = (
        df["niche"]
        .fillna("Unknown")
        .astype(str)
        .str.strip()
        .str.title()
    )

    # Remove invalid values
    df = df[
        (df["budget"] >= 0) &
        (df["influencer_count"] > 0) &
        (df["avg_followers"] >= 0) &
        (df["avg_engagement"] >= 0) &
        (df["duration_days"] > 0) &
        (df["actual_engagement"] >= 0)
    ]

    df = df.reset_index(drop=True)

    return df


def preprocess_campaign_data():

    df = load_campaign_data()

    clean_df = clean_campaign_data(df)

    print("Campaign preprocessing completed!")
    print("Total campaigns:", len(clean_df))

    return clean_df


if __name__ == "__main__":

    data = preprocess_campaign_data()

    print("\nClean Campaign Dataset:")
    print(data.head())
