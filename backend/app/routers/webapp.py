from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.routers.deps import get_current_user
from app.services.checkin_service import latest_session
from app.services.hrf_service import earned_today
from app.services.profile_service import ensure_profile
from app.services.task_service import get_today_tasks

router = APIRouter(prefix="/api/webapp", tags=["webapp"])


@router.get("/home")
def home(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    profile = ensure_profile(db, user)
    tasks = get_today_tasks(db, user)
    checkin = latest_session(db, user)
    done = len([task for task in tasks if task.status == "done"])
    progress = round(done / len(tasks) * 100) if tasks else 0
    return {
        "user": {
            "id": user.id,
            "telegram_id": user.telegram_id,
            "name": user.first_name or user.username or "Друг",
            "hrf_balance": user.hrf_balance,
        },
        "profile": {
            "energy_level": profile.energy_level,
            "stress_level": profile.stress_level,
            "mood_level": profile.mood_level,
            "goals": profile.goals or [],
            "main_triggers": profile.main_triggers or [],
        },
        "tasks": [
            {
                "id": task.id,
                "title": task.title,
                "description": task.description,
                "task_type": task.task_type,
                "status": task.status,
                "scheduled_at": task.scheduled_at.isoformat(),
                "hrf_reward": task.hrf_reward,
            }
            for task in tasks
        ],
        "latest_checkin": None
        if checkin is None
        else {
            "id": checkin.id,
            "status": checkin.status,
            "created_at": checkin.created_at.isoformat(),
            "completed_at": checkin.completed_at.isoformat() if checkin.completed_at else None,
            "result": checkin.result_json or {},
        },
        "progress": progress,
        "earned_today": earned_today(db, user),
    }
