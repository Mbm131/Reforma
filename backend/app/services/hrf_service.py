from datetime import datetime, time

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models import HRFTransaction, User


def add_hrf(db: Session, user: User, amount: int, reason: str, related_task_id: int | None = None) -> HRFTransaction:
    user.hrf_balance += amount
    tx = HRFTransaction(user_id=user.id, amount=amount, reason=reason, related_task_id=related_task_id)
    db.add(tx)
    db.commit()
    db.refresh(tx)
    return tx


def earned_today(db: Session, user: User) -> int:
    start = datetime.combine(datetime.utcnow().date(), time.min)
    return (
        db.query(func.coalesce(func.sum(HRFTransaction.amount), 0))
        .filter(HRFTransaction.user_id == user.id, HRFTransaction.created_at >= start)
        .scalar()
        or 0
    )
