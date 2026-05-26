from datetime import datetime

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message as TgMessage
from sqlalchemy.orm import Session

from app.bot.keyboards import (
    checkin_offer_keyboard,
    checkin_question_keyboard,
    delete_confirm_keyboard,
    energy_reboot_keyboard,
    main_keyboard,
    task_done_keyboard,
)
from app.database import SessionLocal
from app.models import (
    CheckInAnswer,
    CheckInSession,
    HRFTransaction,
    Message,
    PsychologicalProfile,
    Recommendation,
    Task,
    User,
)
from app.services.ai_service import (
    analyze_checkin,
    analyze_user_message,
    generate_checkin_reply,
    generate_supportive_reply,
)
from app.services.checkin_service import (
    apply_checkin_to_profile,
    answer_current_question,
    current_question,
    get_active_session,
    result_summary,
    should_offer_checkin,
    start_checkin,
)
from app.services.hrf_service import earned_today
from app.services.profile_service import ensure_profile, profile_to_dict, update_profile_from_analysis
from app.services.task_service import complete_task, create_energy_reboot, get_today_tasks
from app.services.telegram_service import get_or_create_user

router = Router()


def db_session() -> Session:
    return SessionLocal()


def upsert_from_message(db: Session, message: TgMessage) -> User:
    tg = message.from_user
    return get_or_create_user(
        db,
        telegram_id=tg.id,
        username=tg.username,
        first_name=tg.first_name,
        last_name=tg.last_name,
        language_code=tg.language_code,
    )


async def ask_checkin_question(target: TgMessage, session: CheckInSession) -> None:
    question = current_question(session)
    if question is None:
        await target.answer("Check-in уже завершён.")
        return
    await target.answer(question["text"], reply_markup=checkin_question_keyboard(question["key"]))


@router.message(Command("start"))
async def start(message: TgMessage):
    with db_session() as db:
        upsert_from_message(db, message)
    await message.answer(
        "Привет! Я Re:Forma — твой мягкий AI-помощник по состоянию, энергии и привычкам.\n\n"
        "Ты можешь просто написать, как себя чувствуешь. Если данных будет мало, я задам несколько "
        "коротких вопросов и точнее подберу план на день.\n\n"
        "Нажми кнопку ниже, чтобы открыть свой личный экран.",
        reply_markup=main_keyboard(),
    )


@router.message(Command("help"))
async def help_cmd(message: TgMessage):
    await message.answer(
        "Команды Re:Forma:\n"
        "/checkin — короткая оценка состояния\n"
        "/profile — карта состояния\n"
        "/tasks — задачи на сегодня\n"
        "/balance — HRF-баланс\n"
        "/delete_data — удалить данные\n\n"
        "Можно просто написать: «Я устал, нет сил»."
    )


@router.message(Command("checkin"))
async def checkin(message: TgMessage):
    with db_session() as db:
        user = upsert_from_message(db, message)
        session = start_checkin(db, user)
        db.refresh(session)
        question = current_question(session)
    await message.answer("Ок, сделаем короткий check-in. Это займёт меньше минуты.")
    if question:
        await message.answer(question["text"], reply_markup=checkin_question_keyboard(question["key"]))


@router.message(Command("profile"))
async def profile(message: TgMessage):
    with db_session() as db:
        user = upsert_from_message(db, message)
        profile_obj = ensure_profile(db, user)
        await message.answer(
            "Твоя карта состояния сейчас:\n"
            f"Energy: {profile_obj.energy_level}/10\n"
            f"Stress: {profile_obj.stress_level}/10\n"
            f"Mood: {profile_obj.mood_level}/10\n"
            f"Триггеры: {', '.join(profile_obj.main_triggers or []) or 'пока мало данных'}"
        )


@router.message(Command("tasks"))
async def tasks(message: TgMessage):
    with db_session() as db:
        user = upsert_from_message(db, message)
        today = get_today_tasks(db, user)
        if not today:
            await message.answer("На сегодня задач пока нет. Напиши, как ты себя чувствуешь, или запусти /checkin.")
            return
        for task in today:
            status = "готово" if task.status == "done" else "ожидает"
            await message.answer(
                f"{task.title}\n{task.description}\nHRF: +{task.hrf_reward}\nСтатус: {status}",
                reply_markup=None if task.status == "done" else task_done_keyboard(task.id),
            )


@router.message(Command("balance"))
async def balance(message: TgMessage):
    with db_session() as db:
        user = upsert_from_message(db, message)
        await message.answer(f"У тебя {user.hrf_balance} HRF.\nСегодня ты заработал {earned_today(db, user)} HRF.")


@router.message(Command("delete_data"))
async def delete_data(message: TgMessage):
    await message.answer(
        "Удалить сообщения, профиль, check-in, задачи, HRF-транзакции и рекомендации? Это действие нельзя отменить.",
        reply_markup=delete_confirm_keyboard(),
    )


@router.callback_query(F.data == "delete_data:cancel")
async def delete_cancel(callback: CallbackQuery):
    await callback.message.edit_text("Удаление отменено.")
    await callback.answer()


@router.callback_query(F.data == "delete_data:confirm")
async def delete_confirm(callback: CallbackQuery):
    with db_session() as db:
        user = db.query(User).filter(User.telegram_id == callback.from_user.id).one_or_none()
        if user:
            db.query(Message).filter(Message.user_id == user.id).delete()
            db.query(PsychologicalProfile).filter(PsychologicalProfile.user_id == user.id).delete()
            db.query(Task).filter(Task.user_id == user.id).delete()
            db.query(HRFTransaction).filter(HRFTransaction.user_id == user.id).delete()
            db.query(Recommendation).filter(Recommendation.user_id == user.id).delete()
            sessions = db.query(CheckInSession).filter(CheckInSession.user_id == user.id).all()
            for session in sessions:
                db.query(CheckInAnswer).filter(CheckInAnswer.session_id == session.id).delete()
            db.query(CheckInSession).filter(CheckInSession.user_id == user.id).delete()
            db.delete(user)
            db.commit()
    await callback.message.edit_text("Ваши данные удалены. Вы можете начать заново в любой момент.")
    await callback.answer()


@router.callback_query(F.data == "checkin:start")
async def checkin_start_callback(callback: CallbackQuery):
    with db_session() as db:
        user = get_or_create_user(db, telegram_id=callback.from_user.id, username=callback.from_user.username)
        session = start_checkin(db, user)
        db.refresh(session)
        question = current_question(session)
    await callback.message.answer("Хорошо. Задам несколько коротких вопросов, без оценок и давления.")
    if question:
        await callback.message.answer(question["text"], reply_markup=checkin_question_keyboard(question["key"]))
    await callback.answer()


@router.callback_query(F.data.startswith("checkin:answer:"))
async def checkin_answer_callback(callback: CallbackQuery):
    _, _, question_key, answer_value = callback.data.split(":", maxsplit=3)
    with db_session() as db:
        user = get_or_create_user(db, telegram_id=callback.from_user.id, username=callback.from_user.username)
        session = get_active_session(db, user)
        if session is None:
            await callback.answer("Check-in уже завершён. Запусти /checkin, если хочешь пройти заново.", show_alert=False)
            return
        question = current_question(session)
        if question is None or question["key"] != question_key:
            await callback.answer("Этот вопрос уже неактуален.", show_alert=False)
            return
        labels = dict(question["options"])
        session, finished = answer_current_question(db, session, answer_value, labels.get(answer_value))
        db.refresh(session)
        if finished:
            result = dict(session.result_json or {})
            result["session_id"] = session.id
            profile_obj = ensure_profile(db, user)
            refined = analyze_checkin(None, result, profile_to_dict(profile_obj))
            session.result_json = refined
            apply_checkin_to_profile(db, user, refined)
            reply = generate_checkin_reply(refined, profile_to_dict(ensure_profile(db, user)))
            db.add(
                Message(
                    user_id=user.id,
                    role="assistant",
                    text=reply,
                    analysis_json={"checkin_result": refined},
                    created_at=datetime.utcnow(),
                )
            )
            db.commit()
            next_question = None
        else:
            next_question = current_question(session)

    await callback.message.edit_reply_markup(reply_markup=None)
    if finished:
        await callback.message.answer(result_summary(refined))
        await callback.message.answer(reply, reply_markup=energy_reboot_keyboard())
    elif next_question:
        await callback.message.answer(next_question["text"], reply_markup=checkin_question_keyboard(next_question["key"]))
    await callback.answer()


@router.callback_query(F.data == "energy_reboot:create")
async def create_reboot(callback: CallbackQuery):
    with db_session() as db:
        user = get_or_create_user(db, telegram_id=callback.from_user.id, username=callback.from_user.username)
        tasks = create_energy_reboot(db, user)
    await callback.message.answer(
        "Добавил Energy Reboot в план на сегодня: дыхание, растяжка, прогулка и микро-CBT.\n"
        "Это мягкие wellness-практики, не медицинские назначения."
    )
    for task in tasks:
        await callback.message.answer(f"{task.title}\n+{task.hrf_reward} HRF", reply_markup=task_done_keyboard(task.id))
    await callback.answer("Готово")


@router.callback_query(F.data.startswith("task:done:"))
async def task_done(callback: CallbackQuery):
    task_id = int(callback.data.split(":")[-1])
    with db_session() as db:
        user = get_or_create_user(db, telegram_id=callback.from_user.id, username=callback.from_user.username)
        task = complete_task(db, user, task_id)
    await callback.message.edit_text(f"{task.title}\nГотово. +{task.hrf_reward} HRF.\nМаленький шаг засчитан.")
    await callback.answer()


@router.message(F.text)
async def free_text(message: TgMessage):
    with db_session() as db:
        user = upsert_from_message(db, message)
        profile_obj = ensure_profile(db, user)
        current_profile = profile_to_dict(profile_obj)
        user_message = Message(user_id=user.id, role="user", text=message.text, analysis_json=None)
        db.add(user_message)
        db.commit()

        analysis = analyze_user_message(message.text, current_profile)
        user_message.analysis_json = analysis
        updated_profile = update_profile_from_analysis(db, user, analysis)
        reply = generate_supportive_reply(message.text, analysis, profile_to_dict(updated_profile))
        db.add(Message(user_id=user.id, role="assistant", text=reply, analysis_json=None, created_at=datetime.utcnow()))
        db.commit()

    needs_checkin = analysis.get("needs_checkin") or should_offer_checkin(analysis)
    needs_reboot = analysis.get("burnout_risk") in {"medium", "high"} or analysis.get("energy_level", 10) <= 4
    if needs_checkin:
        await message.answer(reply, reply_markup=checkin_offer_keyboard())
    else:
        await message.answer(reply, reply_markup=energy_reboot_keyboard() if needs_reboot else None)
