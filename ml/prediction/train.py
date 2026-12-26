
import os
import joblib

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.ensemble import RandomForestRegressor
from sklearn.pipeline import Pipeline

from preprocessing import preprocess_campaign_data


MODEL_DIR = "ml/saved_models"

NUMERICAL_FEATURES = [
    "budget",
    "influencer_count",
    "avg_followers",
    "avg_engagement",
    "duration_days"
]

CATEGORICAL_FEATURES = [
    "niche"
]


def train_campaign_model():

    print("\nStarting campaign prediction training...")

    # Step 1: Load cleaned campaign data
    df = preprocess_campaign_data()

    # Step 2: Separate input and target
    X = df[
        NUMERICAL_FEATURES + CATEGORICAL_FEATURES
    ]

    y = df["actual_engagement"]

    # Step 3: Prepare feature transformation
    preprocessor = ColumnTransformer(
        transformers=[
            (
                "numerical",
                StandardScaler(),
                NUMERICAL_FEATURES
            ),
            (
                "categorical",
                OneHotEncoder(handle_unknown="ignore"),
                CATEGORICAL_FEATURES
            )
        ]
    )

    # Step 4: Create Random Forest model
    random_forest = RandomForestRegressor(
        n_estimators=100,
        random_state=42,
        max_depth=5
    )

    # Step 5: Combine preprocessing and model
    model = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("regressor", random_forest)
        ]
    )

    # Step 6: Train the model
    model.fit(X, y)

    # Step 7: Create model folder
    os.makedirs(MODEL_DIR, exist_ok=True)

    # Step 8: Save complete pipeline
    model_path = os.path.join(
        MODEL_DIR,
        "campaign_prediction_model.pkl"
    )

    joblib.dump(model, model_path)

    print("\nCampaign model training completed!")
    print("Training records:", len(df))
    print("Model saved at:", model_path)


if __name__ == "__main__":

    train_campaign_model()
