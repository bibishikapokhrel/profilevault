from fastapi import APIRouter, Depends,HTTPException
from sqlalchemy.orm import Session     
from app.schemas.schemas import UserResponse,UpdateProfileRequest
from app.models.models import Users
from app.models.base import get_db
from app.dependencies.dependency import get_current_user
from app.s3 import get_photo_url

router=APIRouter(prefix="/users",tags=["users"])

@router.get("/me", response_model=UserResponse)
def get_user(current_user: Users = Depends(get_current_user)):
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        display_name=current_user.display_name,
        profile_photo_url=get_photo_url(current_user.picture_key) if current_user.picture_key else None,
    )
@router.patch("/me", response_model=UserResponse)
def update_user(
    body:UpdateProfileRequest,
    current_user: Users =Depends(get_current_user),
    db:Session=Depends(get_db),
):
    if not body.display_name.strip():
        raise HTTPException(status_code=400,detail="Display name cannot be empty")
    current_user.display_name=body.display_name.strip()
    db.add(current_user)
    db.commit()
    db.refresh(current_user)
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        display_name=current_user.display_name,
        profile_photo_url=get_photo_url(current_user.picture_key) if current_user.picture_key else None
    )
