
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "data" / "social_media_influencers_instagram.csv"
OUTPUT_DIR = BASE_DIR / "data" / "processed"
OUTPUT_FILE = OUTPUT_DIR / "influencers_clean.csv"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def convert_metric(value):
    if pd.isna(value):
        return None

    value = str(value).strip().replace(",", "")

    if not value:
        return None

    multiplier = 1

    if value.endswith("K"):
        multiplier = 1_000
        value = value[:-1]
    elif value.endswith("M"):
        multiplier = 1_000_000
        value = value[:-1]
    elif value.endswith("B"):
        multiplier = 1_000_000_000
        value = value[:-1]

    try:
        return float(value) * multiplier
    except ValueError:
        return None


df = pd.read_csv(INPUT_FILE, encoding="utf-8-sig")

df.columns = [
    str(col).replace("\n", "").strip()
    for col in df.columns
]

column_mapping = {
    "Influencer insta name": "influencer_name",
    "instagram name": "instagram_handle",
    "category_1": "niche",
    "category_2": "sub_niche",
    "Followers": "followers",
    "Audience country(mostly)": "audience_country",
    "Authentic engagement": "authentic_engagement",
    "Engagement avg": "engagement_avg"
}

df.rename(columns=column_mapping, inplace=True)

text_columns = [
    "influencer_name",
    "instagram_handle",
    "niche",
    "sub_niche",
    "audience_country"
]

for col in text_columns:
    if col in df.columns:
        df[col] = df[col].apply(
            lambda x: x.strip() if isinstance(x, str) else x
        )

for col in ["followers", "authentic_engagement", "engagement_avg"]:
    if col in df.columns:
        df[col] = df[col].apply(convert_metric)

df.drop_duplicates(
    subset=["instagram_handle"],
    keep="first",
    inplace=True
)
# Remove records without Instagram handle
df["instagram_handle"] = df["instagram_handle"].replace(
    r"^\s*$", pd.NA, regex=True
)

df.dropna(subset=["instagram_handle"], inplace=True)

# Handle missing categorical values
for col in ["niche", "sub_niche", "audience_country"]:
    df[col] = df[col].fillna("Unknown")
    df[col] = df[col].replace("", "Unknown")

df.to_csv(OUTPUT_FILE, index=False)

print("===== COLLABCONNECT DATA CLEANING =====")
print("Total records:", len(df))
print("\nColumns:")
print(df.columns.tolist())
print("\nMissing values:")
print(df.isnull().sum())
print("\nData types:")
print(df.dtypes)
print("\nSaved file:", OUTPUT_FILE)
