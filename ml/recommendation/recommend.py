
import numpy as np
import pandas as pd

from sklearn.metrics.pairwise import cosine_similarity

from .preprocessing import preprocess_dataset
from .feature_engineering import transform_influencer_features


from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATASET_PATH = PROJECT_ROOT / "datasets" / "influencers.csv"


def recommend_influencers(campaign, top_n=5):
    """
    Recommend influencers based on campaign requirements.
    """

    # STEP 1: Load and clean influencer dataset
    df = preprocess_dataset(DATASET_PATH)

    # STEP 2: Filter eligible influencers
    eligible = df[
        (df["followers"] >= campaign["min_followers"]) &
        (df["followers"] <= campaign["max_followers"]) &
        (df["engagement_rate"] >= campaign["min_engagement"]) &
        (df["price"] <= campaign["budget"]) &
        (df["location"].str.lower() == campaign["location"].lower()) &
        (df["niche"].str.lower() == campaign["niche"].lower()) &
        (df["platform"].str.lower() == campaign["platform"].lower())
    ].copy()

    # STEP 3: Check if eligible influencers exist
    if eligible.empty:
        print("No matching influencers found!")
        return []

    # STEP 4: Convert influencer data into numerical features
    influencer_features, transformer = (
        transform_influencer_features(df)
    )

    # STEP 5: Select features of eligible influencers
    eligible_positions = eligible.index.tolist()

    eligible_features = influencer_features[
        eligible_positions
    ]

    # STEP 6: Create campaign profile
    campaign_profile = pd.DataFrame([{
        "niche": campaign["niche"],
        "location": campaign["location"],
        "platform": campaign["platform"],
        "followers": (
            campaign["min_followers"] +
            campaign["max_followers"]
        ) / 2,
        "engagement_rate": campaign["min_engagement"],
        "average_views": df["average_views"].median(),
        "price": campaign["budget"]
    }])

    # STEP 7: Transform campaign profile
    campaign_features = transformer.transform(
        campaign_profile
    )

    # STEP 8: Calculate Cosine Similarity
    scores = cosine_similarity(
        campaign_features,
        eligible_features
    )[0]

    # STEP 9: Convert similarity into percentage
    eligible["match_score"] = (
        np.clip(scores, 0, 1) * 100
    ).round(2)

    # STEP 10: Sort influencers by match score
    results = eligible.sort_values(
        by="match_score",
        ascending=False
    )

    # STEP 11: Return top recommendations
    return results[
        [
            "influencer_id",
            "name",
            "niche",
            "location",
            "platform",
            "followers",
            "engagement_rate",
            "price",
            "match_score"
        ]
    ].head(top_n).to_dict(orient="records")


# TEST THE RECOMMENDATION SYSTEM
if __name__ == "__main__":

    campaign = {
        "niche": "Food",
        "location": "Thane",
        "platform": "Instagram",
        "budget": 5000,
        "min_followers": 10000,
        "max_followers": 30000,
        "min_engagement": 4.0
    }

    recommendations = recommend_influencers(
        campaign,
        top_n=5
    )

    print("\nRECOMMENDED INFLUENCERS")
    print("========================")

    if recommendations:

        for influencer in recommendations:

            print("\nName:", influencer["name"])
            print("Location:", influencer["location"])
            print("Niche:", influencer["niche"])
            print("Followers:", influencer["followers"])
            print("Engagement:", influencer["engagement_rate"], "%")
            print("Price: ₹", influencer["price"])
            print("Match Score:", influencer["match_score"], "%")

    else:
        print("No influencers satisfy the campaign requirements.")
