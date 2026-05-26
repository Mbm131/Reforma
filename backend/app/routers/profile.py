from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.routers.deps import get_current_user
from app.schemas.common import ProfilePatch, ProfileRead
from app.services.profile_service import ensure_profile

router = APIRouter(prefix="/api/profile", tags=["profile"])


@router.get("/me", response_model=ProfileRead)
def get_profile(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return ensure_profile(db, user)


@router.patch("/me", response_model=ProfileRead)
def patch_profile(payload: ProfilePatch, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    profile = ensure_profile(db, user)
    for field, value in payload.model_dump(exclude_none=True).items():
        setattr(profile, field, value)
    db.commit()
    db.refresh(profile)
    return profile
