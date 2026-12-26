
import os
import joblib

from preprocessing import preprocess_dataset
from feature_engineering import transform_influencer_features


DATASET_PATH = "ml/datasets/influencers.csv"
MODEL_DIR = "ml/saved_models"


def train_recommendation_system():

    print("\nStarting recommendation model preparation...")

    # Step 1: Load and preprocess data
    df = preprocess_dataset(DATASET_PATH)

    # Step 2: Create numerical features
    features, transformer = transform_influencer_features(df)

    # Step 3: Create saved_models folder
    os.makedirs(MODEL_DIR, exist_ok=True)

    # Step 4: Save fitted transformer
    transformer_path = os.path.join(
        MODEL_DIR,
        "recommendation_transformer.pkl"
    )

    joblib.dump(transformer, transformer_path)

    # Step 5: Save cleaned influencer data
    data_path = os.path.join(
        MODEL_DIR,
        "influencers.pkl"
    )

    joblib.dump(df, data_path)

    # Step 6: Display results
    print("\nRecommendation preparation completed!")
    print("Total influencer profiles:", len(df))
    print("Feature dimensions:", features.shape)

    print("\nSaved files:")
    print(transformer_path)
    print(data_path)


if __name__ == "__main__":
    train_recommendation_system()
