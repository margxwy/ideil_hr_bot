from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def get_main_kb():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📚 База знань та Регламенти"), KeyboardButton(text="👥 Тимліди та Стеки")],
            [KeyboardButton(text="📝 Подати заявку (Day-Off / Лікарняний)")]
        ],
        resize_keyboard=True
    )