
import os
import joblib
import pandas as pd

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = PROJECT_ROOT / "saved_models" / "anomaly_detection_model.pkl"

FEATURES = [
    "followers",
    "engagement_rate",
    "average_views"
]


def detect_anomaly(influencer):
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(
            "Model not found. Run train.py first."
        )

    model = joblib.load(MODEL_PATH)

    missing = [
        feature for feature in FEATURES
        if feature not in influencer
    ]

    if missing:
        raise ValueError(
            f"Missing influencer details: {missing}"
        )

    data = pd.DataFrame(
        [{feature: influencer[feature] for feature in FEATURES}]
    )

    prediction = model.predict(data)[0]
    score = model.decision_function(data)[0]

    if prediction == -1:
        status = "Unusual Profile - Manual Review Required"
    else:
        status = "Normal Profile"

    return {
        "status": status,
        "anomaly_score": round(float(score), 4)
    }


if __name__ == "__main__":

    test_influencers = [
        {
            "name": "Rahul",
            "followers": 15000,
            "engagement_rate": 4.5,
            "average_views": 8000
        },
        {
            "name": "FakePattern1",
            "followers": 10000,
            "engagement_rate": 25.0,
            "average_views": 95000
        }
    ]

    print("\nINFLUENCER ANOMALY DETECTION")
    print("============================")

    for influencer in test_influencers:
        result = detect_anomaly(influencer)

        print("\nName:", influencer["name"])
        print("Status:", result["status"])
        print("Anomaly Score:", result["anomaly_score"])
