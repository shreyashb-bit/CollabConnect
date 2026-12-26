
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder


CATEGORICAL_FEATURES = [
    "niche",
    "location",
    "platform"
]

NUMERICAL_FEATURES = [
    "followers",
    "engagement_rate",
    "average_views",
    "price"
]


def create_feature_transformer():

    transformer = ColumnTransformer(
        transformers=[
            (
                "categorical",
                OneHotEncoder(handle_unknown="ignore"),
                CATEGORICAL_FEATURES
            ),
            (
                "numerical",
                StandardScaler(),
                NUMERICAL_FEATURES
            )
        ]
    )

    return transformer


def transform_influencer_features(df):

    transformer = create_feature_transformer()

    features = df[
        CATEGORICAL_FEATURES + NUMERICAL_FEATURES
    ]

    transformed_features = transformer.fit_transform(
        features
    )

    return transformed_features, transformer
