from fastapi import Depends, Request
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.services.telegram_service import current_webapp_user


def get_current_user(
    request: Request,
    db: Session = Depends(get_db),
) -> User:
    return current_webapp_user(db, request.headers.get("X-Telegram-Init-Data"))
