from datetime import datetime, time

from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import get_db
from app.models import HRFTransaction, Task, User

router = APIRouter(prefix="/api/admin", tags=["admin"])


def admin_guard(x_admin_token: str | None = Header(default=None, alias="X-Admin-Token")):
    if x_admin_token != get_settings().admin_token:
        raise HTTPException(status_code=403, detail="Admin token required")


@router.get("/stats", dependencies=[Depends(admin_guard)])
def stats(db: Session = Depends(get_db)):
    today = datetime.combine(datetime.utcnow().date(), time.min)
    users = db.query(func.count(User.id)).scalar() or 0
    active_today = db.query(func.count(User.id)).filter(User.last_active_at >= today).scalar() or 0
    done_tasks = db.query(func.count(Task.id)).filter(Task.status == "done").scalar() or 0
    avg_hrf = db.query(func.coalesce(func.avg(User.hrf_balance), 0)).scalar() or 0
    return {
        "users": users,
        "active_today": active_today,
        "completed_tasks": done_tasks,
        "average_hrf": round(float(avg_hrf), 2),
        "latest_errors": [],
    }
