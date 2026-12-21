
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.review import Review
from app.schemas.review import ReviewCreate, ReviewUpdate


# 1. Create Review

def create_review(
    db: Session,
    review_data: ReviewCreate,
    reviewer_user_id: int
):

    existing_review = db.query(Review).filter(
        Review.collaboration_id == review_data.collaboration_id,
        Review.reviewer_user_id == reviewer_user_id
    ).first()

    if existing_review:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You have already reviewed this collaboration"
        )

    new_review = Review(
        collaboration_id=review_data.collaboration_id,
        reviewer_user_id=reviewer_user_id,
        reviewed_user_id=review_data.reviewed_user_id,
        rating=review_data.rating,
        comment=review_data.comment
    )

    db.add(new_review)
    db.commit()
    db.refresh(new_review)

    return new_review


# 2. Get Review By ID

def get_review(db: Session, review_id: int):

    review = db.query(Review).filter(
        Review.review_id == review_id
    ).first()

    if not review:
        raise HTTPException(
            status_code=404,
            detail="Review not found"
        )

    return review


# 3. Get All Reviews

def get_all_reviews(db: Session):

    return db.query(Review).all()


# 4. Update Review

def update_review(
    db: Session,
    review_id: int,
    review_data: ReviewUpdate
):

    review = get_review(db, review_id)

    update_data = review_data.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(review, key, value)

    db.commit()
    db.refresh(review)

    return review


# 5. Delete Review

def delete_review(db: Session, review_id: int):

    review = get_review(db, review_id)

    db.delete(review)
    db.commit()

    return {"message": "Review deleted successfully"}
