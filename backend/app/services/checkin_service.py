from datetime import datetime
from typing import Any

from sqlalchemy.orm import Session

from app.models import CheckInAnswer, CheckInSession, PsychologicalProfile, User
from app.services.profile_service import ensure_profile


CHECKIN_QUESTIONS: list[dict[str, Any]] = [
    {
        "key": "energy_level",
        "text": "Энергия сейчас от 1 до 10?",
        "options": [(str(i), str(i)) for i in range(1, 11)],
    },
    {
        "key": "stress_level",
        "text": "Стресс сейчас от 1 до 10?",
        "options": [(str(i), str(i)) for i in range(1, 11)],
    },
    {
        "key": "sleep_quality",
        "text": "Какой был сон последние 2 ночи?",
        "options": [("good", "Нормальный"), ("bad", "Плохой"), ("very_bad", "Почти не спал")],
    },
    {
        "key": "body_tension",
        "text": "Где больше всего напряжения в теле?",
        "options": [
            ("none", "Нет"),
            ("neck", "Шея"),
            ("back", "Спина"),
            ("chest", "Грудь"),
            ("belly", "Живот"),
        ],
    },
    {
        "key": "main_pressure",
        "text": "Что сильнее всего давит сейчас?",
        "options": [
            ("work", "Работа"),
            ("relationships", "Отношения"),
            ("health", "Здоровье"),
            ("money", "Деньги"),
            ("unknown", "Не знаю"),
        ],
    },
    {
        "key": "duration",
        "text": "Как долго это состояние держится?",
        "options": [("today", "Сегодня"), ("days", "Несколько дней"), ("week_plus", "Больше недели")],
    },
    {
        "key": "desired_support",
        "text": "Что сейчас больше всего нужно?",
        "options": [
            ("recover", "Восстановиться"),
            ("calm", "Успокоиться"),
            ("understand", "Разобраться"),
            ("plan", "План действий"),
        ],
    },
]


def should_offer_checkin(analysis: dict) -> bool:
    return (
        analysis.get("energy_level", 10) <= 4
        or analysis.get("stress_level", 0) >= 7
        or analysis.get("burnout_risk") in {"medium", "high"}
        or analysis.get("confidence", 1) < 0.55
    )


def get_active_session(db: Session, user: User) -> CheckInSession | None:
    return (
        db.query(CheckInSession)
        .filter(CheckInSession.user_id == user.id, CheckInSession.status == "active")
        .order_by(CheckInSession.created_at.desc())
        .first()
    )


def start_checkin(db: Session, user: User) -> CheckInSession:
    active = get_active_session(db, user)
    if active:
        return active
    session = CheckInSession(user_id=user.id, status="active", current_step=0)
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


def latest_session(db: Session, user: User) -> CheckInSession | None:
    return (
        db.query(CheckInSession)
        .filter(CheckInSession.user_id == user.id)
        .order_by(CheckInSession.created_at.desc())
        .first()
    )


def current_question(session: CheckInSession) -> dict[str, Any] | None:
    if session.current_step >= len(CHECKIN_QUESTIONS):
        return None
    return CHECKIN_QUESTIONS[session.current_step]


def answer_current_question(
    db: Session,
    session: CheckInSession,
    answer_value: str,
    answer_label: str | None = None,
) -> tuple[CheckInSession, bool]:
    question = current_question(session)
    if question is None:
        return session, True

    allowed_values = {value for value, _ in question["options"]}
    if answer_value not in allowed_values:
        raise ValueError("Unsupported check-in answer")

    label = answer_label or dict(question["options"]).get(answer_value, answer_value)
    db.add(
        CheckInAnswer(
            session_id=session.id,
            question_key=question["key"],
            answer_value=answer_value,
            answer_label=label,
        )
    )
    db.flush()
    session.current_step += 1
    finished = session.current_step >= len(CHECKIN_QUESTIONS)
    if finished:
        session.status = "completed"
        session.completed_at = datetime.utcnow()
        result = build_result_from_db(db, session)
        result["session_id"] = session.id
        session.result_json = result
        apply_checkin_to_profile(db, session.user, session.result_json)
    db.commit()
    db.refresh(session)
    return session, finished


def answers_dict(session: CheckInSession) -> dict[str, str]:
    return {answer.question_key: answer.answer_value for answer in session.answers}


def build_result_from_db(db: Session, session: CheckInSession) -> dict[str, Any]:
    answers = (
        db.query(CheckInAnswer)
        .filter(CheckInAnswer.session_id == session.id)
        .order_by(CheckInAnswer.created_at.asc())
        .all()
    )
    data = {answer.question_key: answer.answer_value for answer in answers}
    return build_result_from_data(data)


def build_result(session: CheckInSession) -> dict[str, Any]:
    return build_result_from_data(answers_dict(session))


def build_result_from_data(data: dict[str, str]) -> dict[str, Any]:
    energy = int(data.get("energy_level", 5))
    stress = int(data.get("stress_level", 5))
    sleep_quality = data.get("sleep_quality", "good")
    body_tension = data.get("body_tension", "none")
    main_pressure = data.get("main_pressure", "unknown")
    duration = data.get("duration", "today")

    burnout_score = 0
    burnout_score += 2 if energy <= 3 else 1 if energy <= 5 else 0
    burnout_score += 2 if stress >= 8 else 1 if stress >= 6 else 0
    burnout_score += 2 if sleep_quality == "very_bad" else 1 if sleep_quality == "bad" else 0
    burnout_score += 1 if duration in {"days", "week_plus"} else 0
    burnout_risk = "high" if burnout_score >= 6 else "medium" if burnout_score >= 3 else "low"

    mood_level = max(1, min(10, round((energy + (11 - stress)) / 2)))
    triggers = []
    if main_pressure != "unknown":
        triggers.append(f"{main_pressure}_pressure")
    if sleep_quality in {"bad", "very_bad"}:
        triggers.append("sleep_debt")
    if body_tension != "none":
        triggers.append(f"{body_tension}_tension")
    if energy <= 4:
        triggers.append("low_energy")

    return {
        "energy_level": energy,
        "stress_level": stress,
        "mood_level": mood_level,
        "sleep_quality": sleep_quality,
        "sleep_signal": "strong" if sleep_quality in {"bad", "very_bad"} else "none",
        "body_tension": body_tension,
        "body_signal": body_tension if body_tension != "none" else "none",
        "main_pressure": main_pressure,
        "duration": duration,
        "desired_support": data.get("desired_support", "recover"),
        "burnout_risk": burnout_risk,
        "main_triggers": triggers,
        "recommended_protocol": "energy_reboot" if burnout_risk in {"medium", "high"} or energy <= 4 else "soft_plan",
        "confidence": {
            "energy_level": 0.95,
            "stress_level": 0.95,
            "sleep_signal": 0.85,
            "body_signal": 0.75,
            "burnout_risk": 0.75 if burnout_risk == "medium" else 0.82,
        },
    }


def _merge_list(existing: list, additions: list) -> list:
    result = list(existing or [])
    for item in additions:
        if item and item not in result:
            result.append(item)
    return result[:20]


def apply_checkin_to_profile(db: Session, user: User, result: dict[str, Any]) -> PsychologicalProfile:
    profile = ensure_profile(db, user)
    profile.energy_level = result["energy_level"]
    profile.stress_level = result["stress_level"]
    profile.mood_level = result["mood_level"]
    profile.main_triggers = _merge_list(profile.main_triggers or [], result.get("main_triggers", []))
    profile.sleep_notes = {
        **(profile.sleep_notes or {}),
        "last_checkin_quality": result.get("sleep_quality"),
        "last_checkin_at": datetime.utcnow().isoformat(),
    }
    profile.body_notes = {
        **(profile.body_notes or {}),
        "last_tension": result.get("body_tension"),
        "last_checkin_at": datetime.utcnow().isoformat(),
    }
    profile.confidence_json = {
        **(profile.confidence_json or {}),
        **result.get("confidence", {}),
        "last_checkin_id": result.get("session_id"),
        "burnout_risk": result.get("burnout_risk"),
    }
    db.commit()
    db.refresh(profile)
    return profile


def result_summary(result: dict[str, Any]) -> str:
    pressure_labels = {
        "work": "работа",
        "relationships": "отношения",
        "health": "здоровье",
        "money": "деньги",
        "unknown": "пока неясно",
    }
    sleep_labels = {"good": "нормальный", "bad": "плохой", "very_bad": "почти не спал"}
    body_labels = {"none": "нет", "neck": "шея", "back": "спина", "chest": "грудь", "belly": "живот"}
    return (
        "Спасибо, теперь картина понятнее.\n\n"
        f"Energy: {result['energy_level']}/10\n"
        f"Stress: {result['stress_level']}/10\n"
        f"Sleep: {sleep_labels.get(result.get('sleep_quality'), result.get('sleep_quality'))}\n"
        f"Тело: {body_labels.get(result.get('body_tension'), result.get('body_tension'))}\n"
        f"Главный фактор: {pressure_labels.get(result.get('main_pressure'), result.get('main_pressure'))}\n\n"
        f"Это не диагноз, но похоже на {risk_label(result.get('burnout_risk'))}. "
        "Я бы предложил мягкий план восстановления, без давления на себя."
    )


def risk_label(risk: str | None) -> str:
    return {
        "low": "умеренную нагрузку",
        "medium": "перегруз и низкий ресурс",
        "high": "сильный перегруз",
    }.get(risk or "low", "перегруз")
