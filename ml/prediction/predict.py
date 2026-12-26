
import os
import joblib
import pandas as pd

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = PROJECT_ROOT / "saved_models" / "campaign_prediction_model.pkl"

def predict_campaign(campaign):
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(
            "Model not found. Run train.py first."
        )

    model = joblib.load(MODEL_PATH)

    required_features = [
        "budget",
        "influencer_count",
        "avg_followers",
        "avg_engagement",
        "duration_days",
        "niche"
    ]

    missing = [feature for feature in required_features
               if feature not in campaign]

    if missing:
        raise ValueError(f"Missing campaign details: {missing}")

    campaign_data = pd.DataFrame(
        [{feature: campaign[feature] for feature in required_features}]
    )

    prediction = model.predict(campaign_data)[0]

    return round(float(prediction), 2)


if __name__ == "__main__":
    sample_campaign = {
        "budget": 15000,
        "influencer_count": 3,
        "avg_followers": 20000,
        "avg_engagement": 4.5,
        "duration_days": 15,
        "niche": "Food"
    }

    result = predict_campaign(sample_campaign)

    print("\nCAMPAIGN SUCCESS PREDICTION")
    print("===========================")
    print("Predicted engagement:", result, "%")
