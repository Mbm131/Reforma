from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup, WebAppInfo

from app.config import get_settings
from app.services.checkin_service import CHECKIN_QUESTIONS


def main_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Открыть Re:Forma", web_app=WebAppInfo(url=str(get_settings().webapp_url)))],
            [KeyboardButton(text="/checkin"), KeyboardButton(text="/profile"), KeyboardButton(text="/tasks")],
            [KeyboardButton(text="/balance")],
        ],
        resize_keyboard=True,
    )


def energy_reboot_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Добавить Energy Reboot", callback_data="energy_reboot:create")],
        ]
    )


def checkin_offer_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Пройти check-in", callback_data="checkin:start")],
            [InlineKeyboardButton(text="Сразу Energy Reboot", callback_data="energy_reboot:create")],
        ]
    )


def checkin_question_keyboard(question_key: str) -> InlineKeyboardMarkup:
    question = next(item for item in CHECKIN_QUESTIONS if item["key"] == question_key)
    buttons: list[list[InlineKeyboardButton]] = []
    row: list[InlineKeyboardButton] = []
    for value, label in question["options"]:
        row.append(InlineKeyboardButton(text=label, callback_data=f"checkin:answer:{question_key}:{value}"))
        if len(row) == 5:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def task_done_keyboard(task_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Done", callback_data=f"task:done:{task_id}")],
        ]
    )


def delete_confirm_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Да, удалить мои данные", callback_data="delete_data:confirm")],
            [InlineKeyboardButton(text="Отмена", callback_data="delete_data:cancel")],
        ]
    )
