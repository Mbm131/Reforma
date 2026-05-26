import hashlib
import hmac
from datetime import datetime
from urllib.parse import parse_qsl

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models import PsychologicalProfile, User


def verify_init_data(init_data: str) -> dict[str, str]:
    settings = get_settings()
    if not init_data:
        if settings.environment == "development":
            return {"user": '{"id": 1001, "first_name": "Demo", "username": "demo"}'}
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing Telegram initData")

    pairs = dict(parse_qsl(init_data, keep_blank_values=True))
    received_hash = pairs.pop("hash", None)
    if not received_hash or not settings.bot_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid Telegram initData")

    data_check_string = "\n".join(f"{key}={value}" for key, value in sorted(pairs.items()))
    secret_key = hmac.new(b"WebAppData", settings.bot_token.encode(), hashlib.sha256).digest()
    calculated_hash = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(calculated_hash, received_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Bad Telegram signature")
    return pairs


def get_or_create_user(
    db: Session,
    telegram_id: int,
    username: str | None = None,
    first_name: str | None = None,
    last_name: str | None = None,
    language_code: str | None = None,
) -> User:
    user = db.query(User).filter(User.telegram_id == telegram_id).one_or_none()
    if user is None:
        user = User(
            telegram_id=telegram_id,
            username=username,
            first_name=first_name,
            last_name=last_name,
            language_code=language_code,
            last_active_at=datetime.utcnow(),
        )
        db.add(user)
        db.flush()
        db.add(PsychologicalProfile(user_id=user.id))
    else:
        user.username = username or user.username
        user.first_name = first_name or user.first_name
        user.last_name = last_name or user.last_name
        user.language_code = language_code or user.language_code
        user.last_active_at = datetime.utcnow()
    db.commit()
    db.refresh(user)
    return user


def current_webapp_user(
    db: Session,
    x_telegram_init_data: str | None = None,
) -> User:
    import json

    verified = verify_init_data(x_telegram_init_data or "")
    raw_user = verified.get("user", "{}")
    tg_user = json.loads(raw_user)
    return get_or_create_user(
        db,
        telegram_id=int(tg_user["id"]),
        username=tg_user.get("username"),
        first_name=tg_user.get("first_name"),
        last_name=tg_user.get("last_name"),
        language_code=tg_user.get("language_code"),
    )
