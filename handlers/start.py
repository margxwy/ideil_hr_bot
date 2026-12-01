from aiogram import Router, types
from aiogram.filters import CommandStart
from keyboards.reply import get_main_kb

router = Router()

@router.message(CommandStart())
async def cmd_start(message: types.Message):
    welcome_text = (
        f"Привіт, <b>{message.from_user.first_name}</b>! 👋\n"
        "Я внутрішній бот-помічник компанії <b>IDEIL</b>.\n"
        "Обери потрібний розділ у меню нижче:"
    )
    await message.answer(
        welcome_text,
        reply_markup=get_main_kb(),
        parse_mode="HTML"
    )