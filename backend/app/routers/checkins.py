from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.routers.deps import get_current_user
from app.schemas.common import CheckInAnswerIn, CheckInSessionRead
from app.services.checkin_service import (
    answer_current_question,
    current_question,
    latest_session,
    start_checkin,
)

router = APIRouter(prefix="/api/checkins", tags=["checkins"])


@router.get("/latest", response_model=CheckInSessionRead | None)
def latest(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return latest_session(db, user)


@router.post("/start")
def start(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    session = start_checkin(db, user)
    question = current_question(session)
    return {"session": session, "question": question}


@router.post("/{session_id}/answer")
def answer(
    session_id: int,
    payload: CheckInAnswerIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    session = latest_session(db, user)
    if session is None or session.id != session_id:
        raise HTTPException(status_code=404, detail="Check-in session not found")
    session, finished = answer_current_question(db, session, payload.answer_value)
    return {"session": session, "finished": finished, "question": None if finished else current_question(session)}
