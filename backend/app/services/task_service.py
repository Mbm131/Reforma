from datetime import datetime, time, timedelta

from sqlalchemy.orm import Session

from app.models import HRFTransaction, Task, User
from app.services.hrf_service import add_hrf


ENERGY_REBOOT_TASKS = [
    ("Дыхание 4-7-8", "2 минуты мягкого дыхания: вдох 4, задержка 7, выдох 8.", "breathing", 5, 5),
    ("Растяжка шеи и спины 5 минут", "Медленные наклоны шеи и раскрытие грудного отдела без боли.", "stretching", 60, 5),
    ("Прогулка 10 минут", "Спокойная прогулка без цели, только сменить ритм и подышать.", "walk", 18 * 60, 5),
    ("Микро-CBT: переосмыслить одну мысль", "Запиши одну тяжёлую мысль и найди более бережную формулировку.", "cbt", 120, 10),
]


def create_energy_reboot(db: Session, user: User) -> list[Task]:
    now = datetime.utcnow()
    created: list[Task] = []
    for title, description, task_type, delay_minutes, reward in ENERGY_REBOOT_TASKS:
        scheduled_at = now + timedelta(minutes=delay_minutes)
        if delay_minutes >= 18 * 60:
            scheduled_at = datetime.combine(now.date(), time(hour=18))
        task = Task(
            user_id=user.id,
            title=title,
            description=description,
            task_type=task_type,
            scheduled_at=scheduled_at,
            hrf_reward=reward,
        )
        db.add(task)
        created.append(task)
    db.commit()
    for task in created:
        db.refresh(task)
    return created


def get_today_tasks(db: Session, user: User) -> list[Task]:
    start = datetime.combine(datetime.utcnow().date(), time.min)
    end = start + timedelta(days=1)
    return (
        db.query(Task)
        .filter(Task.user_id == user.id, Task.scheduled_at >= start, Task.scheduled_at < end)
        .order_by(Task.scheduled_at.asc())
        .all()
    )


def complete_task(db: Session, user: User, task_id: int) -> Task:
    task = db.query(Task).filter(Task.id == task_id, Task.user_id == user.id).one()
    if task.status != "done":
        task.status = "done"
        task.completed_at = datetime.utcnow()
        add_hrf(db, user, task.hrf_reward, f"Completed {task.task_type} task", task.id)
        today = get_today_tasks(db, user)
        if today and all(item.status == "done" for item in today):
            start = datetime.combine(datetime.utcnow().date(), time.min)
            already_bonus = (
                db.query(HRFTransaction)
                .filter(
                    HRFTransaction.user_id == user.id,
                    HRFTransaction.reason == "Completed all tasks today",
                    HRFTransaction.created_at >= start,
                )
                .first()
                is not None
            )
            if not already_bonus:
                add_hrf(db, user, 15, "Completed all tasks today")
    db.commit()
    db.refresh(task)
    return task
