
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.ensemble import RandomForestRegressor
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from preprocessing import preprocess_campaign_data

NUMERICAL_FEATURES = [
    "budget",
    "influencer_count",
    "avg_followers",
    "avg_engagement",
    "duration_days"
]

CATEGORICAL_FEATURES = ["niche"]


def evaluate_model():
    print("\nCAMPAIGN MODEL EVALUATION")
    print("=========================")

    df = preprocess_campaign_data()

    X = df[NUMERICAL_FEATURES + CATEGORICAL_FEATURES]
    y = df["actual_engagement"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42
    )

    preprocessor = ColumnTransformer(
        transformers=[
            ("numerical", StandardScaler(), NUMERICAL_FEATURES),
            ("categorical",
             OneHotEncoder(handle_unknown="ignore"),
             CATEGORICAL_FEATURES)
        ]
    )

    model = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("regressor", RandomForestRegressor(
                n_estimators=100,
                random_state=42,
                max_depth=5
            ))
        ]
    )

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    mae = mean_absolute_error(y_test, predictions)
    mse = mean_squared_error(y_test, predictions)
    rmse = mse ** 0.5
    r2 = r2_score(y_test, predictions)

    print("\nEvaluation Results")
    print("------------------")
    print("Training records:", len(X_train))
    print("Testing records:", len(X_test))
    print("MAE:", round(mae, 2))
    print("RMSE:", round(rmse, 2))
    print("R2 Score:", round(r2, 2))


if __name__ == "__main__":
    evaluate_model()
