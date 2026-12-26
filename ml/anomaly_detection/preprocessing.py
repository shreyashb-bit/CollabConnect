
import pandas as pd

DATASET_PATH = "ml/datasets/influencers_anomaly.csv"

REQUIRED_COLUMNS = [
    "influencer_id",
    "name",
    "followers",
    "engagement_rate",
    "average_views"
]


def preprocess_data():
    df = pd.read_csv(DATASET_PATH)

    missing = [
        column for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    df = df[REQUIRED_COLUMNS].copy()

    df = df.drop_duplicates(subset=["influencer_id"])

    numeric_columns = [
        "followers",
        "engagement_rate",
        "average_views"
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column], errors="coerce"
        )
        df[column] = df[column].fillna(
            df[column].median()
        )

    df = df[
        (df["followers"] > 0) &
        (df["engagement_rate"] >= 0) &
        (df["average_views"] >= 0)
    ]

    df = df.reset_index(drop=True)

    print("Anomaly dataset loaded successfully!")
    print("Total influencer records:", len(df))

    return df


if __name__ == "__main__":
    data = preprocess_data()
    print(data.head())
