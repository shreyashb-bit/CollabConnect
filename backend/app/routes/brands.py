
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status
)
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.brand import Brand
from app.schemas.brand import (
    BrandCreate,
    BrandUpdate,
    BrandResponse
)
from app.core.dependencies import get_current_user


router = APIRouter(
    prefix="/brands",
    tags=["Brands"]
)


# 1. Check Brand Authorization

def get_current_brand(
    current_user=Depends(get_current_user)
):

    if current_user.role != "brand":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only brand users can access this resource"
        )

    return current_user


# 2. Create Brand Profile

@router.post(
    "/",
    response_model=BrandResponse,
    status_code=status.HTTP_201_CREATED
)
def create_brand(
    brand_data: BrandCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_brand)
):

    existing_brand = db.query(Brand).filter(
        Brand.user_id == current_user.user_id
    ).first()

    if existing_brand:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Brand profile already exists"
        )

    new_brand = Brand(
        user_id=current_user.user_id,
        brand_name=brand_data.brand_name,
        company_name=brand_data.company_name,
        website=brand_data.website,
        industry=brand_data.industry,
        location=brand_data.location,
        description=brand_data.description,
        logo_url=brand_data.logo_url
    )

    try:
        db.add(new_brand)
        db.commit()
        db.refresh(new_brand)

    except Exception:
        db.rollback()
        raise

    return new_brand


# 3. Get All Brands

@router.get(
    "/",
    response_model=list[BrandResponse]
)
def get_all_brands(
    db: Session = Depends(get_db)
):

    brands = db.query(Brand).all()

    return brands


# 4. Get Brand By ID

@router.get(
    "/{brand_id}",
    response_model=BrandResponse
)
def get_brand_by_id(
    brand_id: int,
    db: Session = Depends(get_db)
):

    brand = db.query(Brand).filter(
        Brand.brand_id == brand_id
    ).first()

    if not brand:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Brand not found"
        )

    return brand


# 5. Update Brand Profile

@router.put(
    "/me",
    response_model=BrandResponse
)
def update_brand(
    brand_data: BrandUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_brand)
):

    brand = db.query(Brand).filter(
        Brand.user_id == current_user.user_id
    ).first()

    if not brand:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Brand profile not found"
        )

    update_data = brand_data.model_dump(
        exclude_unset=True
    )

    for field, value in update_data.items():
        setattr(brand, field, value)

    try:
        db.commit()
        db.refresh(brand)

    except Exception:
        db.rollback()
        raise

    return brand


# 6. Delete Brand Profile

@router.delete("/me")
def delete_brand(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_brand)
):

    brand = db.query(Brand).filter(
        Brand.user_id == current_user.user_id
    ).first()

    if not brand:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Brand profile not found"
        )

    try:
        db.delete(brand)
        db.commit()

    except Exception:
        db.rollback()
        raise

    return {
        "message": "Brand profile deleted successfully"
    }
