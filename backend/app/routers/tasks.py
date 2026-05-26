from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Task, User
from app.routers.deps import get_current_user
from app.schemas.common import TaskRead
from app.services.task_service import complete_task, create_energy_reboot, get_today_tasks

router = APIRouter(prefix="/api/tasks", tags=["tasks"])


@router.get("/today", response_model=list[TaskRead])
def today(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return get_today_tasks(db, user)


@router.post("/energy-reboot", response_model=list[TaskRead])
def energy_reboot(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return create_energy_reboot(db, user)


@router.post("/{task_id}/done", response_model=TaskRead)
def done(task_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    task = db.get(Task, task_id)
    if task is None or task.user_id != user.id:
        raise HTTPException(status_code=404, detail="Task not found")
    return complete_task(db, user, task_id)
