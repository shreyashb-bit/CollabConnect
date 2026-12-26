
import os
import joblib

from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

from preprocessing import preprocess_data

MODEL_DIR = "ml/saved_models"
MODEL_PATH = os.path.join(
    MODEL_DIR,
    "anomaly_detection_model.pkl"
)

FEATURES = [
    "followers",
    "engagement_rate",
    "average_views"
]


def train_anomaly_model():
    print("\nStarting Anomaly Detection Training...")

    df = preprocess_data()

    X = df[FEATURES]

    model = Pipeline(
        steps=[
            ("scaler", StandardScaler()),
            ("isolation_forest", IsolationForest(
                n_estimators=100,
                contamination=0.25,
                random_state=42
            ))
        ]
    )

    model.fit(X)

    os.makedirs(MODEL_DIR, exist_ok=True)

    joblib.dump(model, MODEL_PATH)

    predictions = model.predict(X)

    normal_count = (predictions == 1).sum()
    anomaly_count = (predictions == -1).sum()

    print("\nAnomaly Detection Training Completed!")
    print("Total profiles:", len(df))
    print("Normal profiles:", normal_count)
    print("Unusual profiles:", anomaly_count)
    print("Model saved at:", MODEL_PATH)


if __name__ == "__main__":
    train_anomaly_model()
