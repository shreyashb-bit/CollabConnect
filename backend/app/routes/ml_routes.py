
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend.app.services.ml_service import (
    get_influencer_recommendations,
    get_campaign_prediction,
    check_influencer_anomaly
)

router = APIRouter(
    prefix="/ml",
    tags=["Machine Learning"]
)


# Campaign details for influencer recommendation
class RecommendationRequest(BaseModel):
    niche: str
    location: str
    platform: str
    budget: float = Field(gt=0)
    min_followers: int = Field(ge=0)
    max_followers: int = Field(gt=0)
    min_engagement: float = Field(ge=0)


# Campaign details for success prediction
class CampaignPredictionRequest(BaseModel):
    budget: float = Field(gt=0)
    influencer_count: int = Field(gt=0)
    avg_followers: float = Field(ge=0)
    avg_engagement: float = Field(ge=0)
    duration_days: int = Field(gt=0)
    niche: str


# Influencer details for anomaly detection
class AnomalyRequest(BaseModel):
    followers: int = Field(gt=0)
    engagement_rate: float = Field(ge=0)
    average_views: float = Field(ge=0)


# 1. Influencer Recommendation API
@router.post("/recommend")
def recommend(request: RecommendationRequest):
    try:
        results = get_influencer_recommendations(
            request.model_dump(),
            top_n=5
        )

        return {
            "success": True,
            "total_recommendations": len(results),
            "recommendations": results
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# 2. Campaign Success Prediction API
@router.post("/predict-campaign")
def predict_campaign_route(request: CampaignPredictionRequest):
    try:
        prediction = get_campaign_prediction(
            request.model_dump()
        )

        return {
            "success": True,
            "predicted_engagement": prediction
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# 3. Influencer Anomaly Detection API
@router.post("/detect-anomaly")
def detect_anomaly_route(request: AnomalyRequest):
    try:
        result = check_influencer_anomaly(
            request.model_dump()
        )

        return {
            "success": True,
            "result": result
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
