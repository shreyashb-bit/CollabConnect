
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db

from app.models.collaboration import Collaboration

from app.schemas.collaboration import (
    CollaborationCreate,
    CollaborationUpdate,
    CollaborationResponse
)

from app.core.dependencies import get_current_user


router = APIRouter(
    prefix="/collaborations",
    tags=["Collaborations"]
)


# 1. Create Collaboration

@router.post(
    "/",
    response_model=CollaborationResponse,
    status_code=status.HTTP_201_CREATED
)
def create_collaboration(
    collaboration_data: CollaborationCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    new_collaboration = Collaboration(
        **collaboration_data.model_dump()
    )

    try:
        db.add(new_collaboration)
        db.commit()
        db.refresh(new_collaboration)

    except Exception:
        db.rollback()
        raise

    return new_collaboration


# 2. Get All Collaborations

@router.get(
    "/",
    response_model=list[CollaborationResponse]
)
def get_all_collaborations(
    db: Session = Depends(get_db)
):

    collaborations = db.query(Collaboration).all()

    return collaborations


# 3. Get Collaboration By ID

@router.get(
    "/{collaboration_id}",
    response_model=CollaborationResponse
)
def get_collaboration_by_id(
    collaboration_id: int,
    db: Session = Depends(get_db)
):

    collaboration = db.query(Collaboration).filter(
        Collaboration.collaboration_id == collaboration_id
    ).first()

    if not collaboration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Collaboration not found"
        )

    return collaboration


# 4. Update Collaboration

@router.patch(
    "/{collaboration_id}",
    response_model=CollaborationResponse
)
def update_collaboration(
    collaboration_id: int,
    collaboration_data: CollaborationUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    collaboration = db.query(Collaboration).filter(
        Collaboration.collaboration_id == collaboration_id
    ).first()

    if not collaboration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Collaboration not found"
        )

    update_data = collaboration_data.model_dump(
        exclude_unset=True
    )

    for field, value in update_data.items():
        setattr(collaboration, field, value)

    try:
        db.commit()
        db.refresh(collaboration)

    except Exception:
        db.rollback()
        raise

    return collaboration


# 5. Delete Collaboration

@router.delete("/{collaboration_id}")
def delete_collaboration(
    collaboration_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    collaboration = db.query(Collaboration).filter(
        Collaboration.collaboration_id == collaboration_id
    ).first()

    if not collaboration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Collaboration not found"
        )

    try:
        db.delete(collaboration)
        db.commit()

    except Exception:
        db.rollback()
        raise

    return {
        "message": "Collaboration deleted successfully"
    }
