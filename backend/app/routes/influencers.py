
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.influencer import Influencer

from app.schemas.influencer import (
    InfluencerCreate,
    InfluencerUpdate,
    InfluencerResponse
)

from app.core.dependencies import get_current_influencer


router = APIRouter(
    prefix="/influencers",
    tags=["Influencers"]
)


# 1. Create Influencer Profile

@router.post(
    "/",
    response_model=InfluencerResponse,
    status_code=status.HTTP_201_CREATED
)
def create_influencer(
    influencer_data: InfluencerCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_influencer)
):

    existing_influencer = db.query(Influencer).filter(
        Influencer.user_id == current_user.user_id
    ).first()

    if existing_influencer:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Influencer profile already exists"
        )

    new_influencer = Influencer(
        user_id=current_user.user_id,
        **influencer_data.model_dump()
    )

    try:
        db.add(new_influencer)
        db.commit()
        db.refresh(new_influencer)

    except Exception:
        db.rollback()
        raise

    return new_influencer


# 2. Get All Influencers

@router.get(
    "/",
    response_model=list[InfluencerResponse]
)
def get_all_influencers(
    db: Session = Depends(get_db)
):

    influencers = db.query(Influencer).all()

    return influencers


# 3. Get Influencer By ID

@router.get(
    "/{influencer_id}",
    response_model=InfluencerResponse
)
def get_influencer_by_id(
    influencer_id: int,
    db: Session = Depends(get_db)
):

    influencer = db.query(Influencer).filter(
        Influencer.influencer_id == influencer_id
    ).first()

    if not influencer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Influencer not found"
        )

    return influencer


# 4. Update Own Influencer Profile

@router.put(
    "/me",
    response_model=InfluencerResponse
)
def update_influencer(
    influencer_data: InfluencerUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_influencer)
):

    influencer = db.query(Influencer).filter(
        Influencer.user_id == current_user.user_id
    ).first()

    if not influencer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Influencer profile not found"
        )

    update_data = influencer_data.model_dump(
        exclude_unset=True
    )

    for field, value in update_data.items():
        setattr(influencer, field, value)

    try:
        db.commit()
        db.refresh(influencer)

    except Exception:
        db.rollback()
        raise

    return influencer


# 5. Delete Own Influencer Profile

@router.delete("/me")
def delete_influencer(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_influencer)
):

    influencer = db.query(Influencer).filter(
        Influencer.user_id == current_user.user_id
    ).first()

    if not influencer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Influencer profile not found"
        )

    try:
        db.delete(influencer)
        db.commit()

    except Exception:
        db.rollback()
        raise

    return {
        "message": "Influencer profile deleted successfully"
    }
