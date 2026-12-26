
from pathlib import Path
import sys

# Find the main project directory
PROJECT_ROOT = Path(__file__).resolve().parents[3]

# Add project root to Python path
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Import ML functions
from ml.recommendation.recommend import recommend_influencers
from ml.prediction.predict import predict_campaign
from ml.anomaly_detection.detect import detect_anomaly


def get_influencer_recommendations(campaign, top_n=5):
    return recommend_influencers(campaign, top_n)


def get_campaign_prediction(campaign):
    return predict_campaign(campaign)


def check_influencer_anomaly(influencer):
    return detect_anomaly(influencer)
