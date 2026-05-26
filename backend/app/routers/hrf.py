from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import HRFTransaction, User
from app.routers.deps import get_current_user
from app.schemas.common import BalanceRead, TransactionRead
from app.services.hrf_service import earned_today

router = APIRouter(prefix="/api/hrf", tags=["hrf"])


@router.get("/balance", response_model=BalanceRead)
def balance(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return BalanceRead(balance=user.hrf_balance, earned_today=earned_today(db, user))


@router.get("/transactions", response_model=list[TransactionRead])
def transactions(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return (
        db.query(HRFTransaction)
        .filter(HRFTransaction.user_id == user.id)
        .order_by(HRFTransaction.created_at.desc())
        .limit(50)
        .all()
    )
