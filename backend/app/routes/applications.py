
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db

from app.models.application import Application
from app.models.influencer import Influencer

from app.schemas.application import (
    ApplicationCreate,
    ApplicationUpdate,
    ApplicationResponse
)

from app.core.dependencies import get_current_user


router = APIRouter(
    prefix="/applications",
    tags=["Applications"]
)


# 1. Create Application

@router.post(
    "/",
    response_model=ApplicationResponse,
    status_code=status.HTTP_201_CREATED
)
def create_application(
    application_data: ApplicationCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    influencer = db.query(Influencer).filter(
        Influencer.user_id == current_user.user_id
    ).first()

    if not influencer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Influencer profile not found"
        )

    new_application = Application(
        influencer_id=influencer.influencer_id,
        campaign_id=application_data.campaign_id,
        proposal=application_data.proposal,
        proposed_rate=application_data.proposed_rate
    )

    try:
        db.add(new_application)
        db.commit()
        db.refresh(new_application)

    except Exception:
        db.rollback()
        raise

    return new_application


# 2. Get All Applications

@router.get(
    "/",
    response_model=list[ApplicationResponse]
)
def get_all_applications(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    applications = db.query(Application).all()

    return applications


# 3. Get Application By ID

@router.get(
    "/{application_id}",
    response_model=ApplicationResponse
)
def get_application_by_id(
    application_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    application = db.query(Application).filter(
        Application.application_id == application_id
    ).first()

    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found"
        )

    return application


# 4. Update Application

@router.patch(
    "/{application_id}",
    response_model=ApplicationResponse
)
def update_application(
    application_id: int,
    application_data: ApplicationUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    application = db.query(Application).filter(
        Application.application_id == application_id
    ).first()

    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found"
        )

    update_data = application_data.model_dump(
        exclude_unset=True
    )

    for field, value in update_data.items():
        setattr(application, field, value)

    try:
        db.commit()
        db.refresh(application)

    except Exception:
        db.rollback()
        raise

    return application


# 5. Delete Application

@router.delete("/{application_id}")
def delete_application(
    application_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    application = db.query(Application).filter(
        Application.application_id == application_id
    ).first()

    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found"
        )

    try:
        db.delete(application)
        db.commit()

    except Exception:
        db.rollback()
        raise

    return {
        "message": "Application deleted successfully"
    }
