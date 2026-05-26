from datetime import datetime

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message as TgMessage
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import HRFTransaction, Message, PsychologicalProfile, Recommendation, Task, User
from app.services.ai_service import analyze_user_message, generate_supportive_reply
from app.services.hrf_service import earned_today
from app.services.profile_service import ensure_profile, profile_to_dict, update_profile_from_analysis
from app.services.task_service import complete_task, create_energy_reboot, get_today_tasks
from app.services.telegram_service import get_or_create_user
from app.bot.keyboards import delete_confirm_keyboard, energy_reboot_keyboard, main_keyboard, task_done_keyboard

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


@router.message(Command("start"))
async def start(message: TgMessage):
    with db_session() as db:
        upsert_from_message(db, message)
    await message.answer(
        "Привет! Я Re:Forma — твой мягкий AI-помощник по состоянию, энергии и привычкам.\n\n"
        "Ты можешь просто написать, как себя чувствуешь. Я помогу разобрать состояние, предложу "
        "маленькие действия на день и буду постепенно собирать твою карту состояния.\n\n"
        "Нажми кнопку ниже, чтобы открыть свой личный экран.",
        reply_markup=main_keyboard(),
    )


@router.message(Command("help"))
async def help_cmd(message: TgMessage):
    await message.answer(
        "Команды Re:Forma:\n"
        "/profile — карта состояния\n"
        "/tasks — задачи на сегодня\n"
        "/balance — HRF-баланс\n"
        "/delete_data — удалить данные\n\n"
        "Можно просто написать: «Я устал, нет сил»."
    )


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
            await message.answer("На сегодня задач пока нет. Напиши, как ты себя чувствуешь, и я предложу мягкий шаг.")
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
        "Удалить сообщения, профиль, задачи, HRF-транзакции и рекомендации? Это действие нельзя отменить.",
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
            db.delete(user)
            db.commit()
    await callback.message.edit_text("Ваши данные удалены. Вы можете начать заново в любой момент.")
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

    needs_reboot = analysis.get("burnout_risk") in {"medium", "high"} or analysis.get("energy_level", 10) <= 4
    await message.answer(reply, reply_markup=energy_reboot_keyboard() if needs_reboot else None)
    if analysis.get("confidence", 1) < 0.4:
        await message.answer("Можно один уточняющий вопрос: это больше про усталость тела, тревогу или перегруз мыслями?")
