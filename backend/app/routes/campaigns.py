
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.campaign import Campaign

from app.core.dependencies import get_current_user


router = APIRouter(
    prefix="/campaigns",
    tags=["Campaigns"]
)


# 1. Create Campaign

@router.post("/", status_code=status.HTTP_201_CREATED)
def create_campaign(
    campaign_data: dict,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    new_campaign = Campaign(
        **campaign_data
    )

    try:
        db.add(new_campaign)
        db.commit()
        db.refresh(new_campaign)

    except Exception:
        db.rollback()
        raise

    return new_campaign


# 2. Get All Campaigns

@router.get("/")
def get_all_campaigns(
    db: Session = Depends(get_db)
):

    return db.query(Campaign).all()


# 3. Get Campaign By ID

@router.get("/{campaign_id}")
def get_campaign_by_id(
    campaign_id: int,
    db: Session = Depends(get_db)
):

    campaign = db.query(Campaign).filter(
        Campaign.campaign_id == campaign_id
    ).first()

    if not campaign:
        raise HTTPException(
            status_code=404,
            detail="Campaign not found"
        )

    return campaign


# 4. Update Campaign

@router.patch("/{campaign_id}")
def update_campaign(
    campaign_id: int,
    campaign_data: dict,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    campaign = db.query(Campaign).filter(
        Campaign.campaign_id == campaign_id
    ).first()

    if not campaign:
        raise HTTPException(
            status_code=404,
            detail="Campaign not found"
        )

    update_data = {
        key: value
        for key, value in campaign_data.items()
        if value is not None
    }

    for field, value in update_data.items():
        setattr(campaign, field, value)

    try:
        db.commit()
        db.refresh(campaign)

    except Exception:
        db.rollback()
        raise

    return campaign


# 5. Delete Campaign

@router.delete("/{campaign_id}")
def delete_campaign(
    campaign_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    campaign = db.query(Campaign).filter(
        Campaign.campaign_id == campaign_id
    ).first()

    if not campaign:
        raise HTTPException(
            status_code=404,
            detail="Campaign not found"
        )

    try:
        db.delete(campaign)
        db.commit()

    except Exception:
        db.rollback()
        raise

    return {
        "message": "Campaign deleted successfully"
    }
