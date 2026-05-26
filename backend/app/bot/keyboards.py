from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup, WebAppInfo

from app.config import get_settings


def main_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Открыть Re:Forma", web_app=WebAppInfo(url=str(get_settings().webapp_url)))],
            [KeyboardButton(text="/profile"), KeyboardButton(text="/tasks"), KeyboardButton(text="/balance")],
        ],
        resize_keyboard=True,
    )


def energy_reboot_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Добавить Energy Reboot", callback_data="energy_reboot:create")],
        ]
    )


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
