
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.review import Review

from app.schemas.review import (
    ReviewCreate,
    ReviewUpdate,
    ReviewResponse
)

from app.core.dependencies import get_current_user


router = APIRouter(
    prefix="/reviews",
    tags=["Reviews"]
)


# 1. Create Review

@router.post(
    "/",
    response_model=ReviewResponse,
    status_code=status.HTTP_201_CREATED
)
def create_review(
    review_data: ReviewCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    new_review = Review(
        collaboration_id=review_data.collaboration_id,
        reviewer_user_id=current_user.user_id,
        reviewed_user_id=review_data.reviewed_user_id,
        rating=review_data.rating,
        comment=review_data.comment
    )

    try:
        db.add(new_review)
        db.commit()
        db.refresh(new_review)

    except Exception:
        db.rollback()
        raise

    return new_review


# 2. Get All Reviews

@router.get(
    "/",
    response_model=list[ReviewResponse]
)
def get_all_reviews(
    db: Session = Depends(get_db)
):

    return db.query(Review).all()


# 3. Get Review By ID

@router.get(
    "/{review_id}",
    response_model=ReviewResponse
)
def get_review_by_id(
    review_id: int,
    db: Session = Depends(get_db)
):

    review = db.query(Review).filter(
        Review.review_id == review_id
    ).first()

    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Review not found"
        )

    return review


# 4. Update Review

@router.patch(
    "/{review_id}",
    response_model=ReviewResponse
)
def update_review(
    review_id: int,
    review_data: ReviewUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    review = db.query(Review).filter(
        Review.review_id == review_id
    ).first()

    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Review not found"
        )

    if review.reviewer_user_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot update someone else's review"
        )

    update_data = review_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(review, field, value)

    try:
        db.commit()
        db.refresh(review)

    except Exception:
        db.rollback()
        raise

    return review


# 5. Delete Review

@router.delete("/{review_id}")
def delete_review(
    review_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    review = db.query(Review).filter(
        Review.review_id == review_id
    ).first()

    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Review not found"
        )

    if review.reviewer_user_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot delete someone else's review"
        )

    try:
        db.delete(review)
        db.commit()

    except Exception:
        db.rollback()
        raise

    return {
        "message": "Review deleted successfully"
    }
