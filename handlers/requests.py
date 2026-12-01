from aiogram import Router, F, types
from aiogram.fsm.context import FSMContext
from states.request_states import DayOffForm
from keyboards.inline import get_request_type_kb
from database import add_request
from config import PM_CHAT_ID

router = Router()

@router.message(F.text == "📝 Подати заявку (Day-Off / Лікарняний)")
async def start_request(message: types.Message, state: FSMContext):
    await state.set_state(DayOffForm.waiting_for_type)
    await message.answer("Оберіть тип заявки:", reply_markup=get_request_type_kb())

@router.callback_query(DayOffForm.waiting_for_type, F.data.startswith("req_"))
async def process_type(callback: types.CallbackQuery, state: FSMContext):
    if callback.data == "req_cancel":
        await state.clear()
        await callback.message.edit_text("Заявку скасовано.")
        return
    
    req_type = "Day-off" if callback.data == "req_day_off" else "Лікарняний"
    await state.update_data(req_type=req_type)
    
    await state.set_state(DayOffForm.waiting_for_dates)
    await callback.message.edit_text(
        f"Ви обрали: <b>{req_type}</b>.\nВкажіть дати (наприклад: <code>25.11 - 27.11</code>):",
        parse_mode="HTML"
    )

@router.message(DayOffForm.waiting_for_dates)
async def process_dates(message: types.Message, state: FSMContext):
    await state.update_data(dates=message.text)
    await state.set_state(DayOffForm.waiting_for_reason)
    await message.answer("Коротко опишіть причину або залишіть коментар:")

@router.message(DayOffForm.waiting_for_reason)
async def process_reason(message: types.Message, state: FSMContext):
    user_data = await state.get_data()
    req_type = user_data['req_type']
    dates = user_data['dates']
    reason = message.text
    user_name = message.from_user.full_name
    username = f"@{message.from_user.username}" if message.from_user.username else "немає"
    
    # 1. Збереження в БД
    await add_request(message.from_user.id, user_name, req_type, dates, reason)
    
    # 2. Відправка повідомлення розробнику/співробітнику
    await message.answer("✅ Вашу заявку прийнято та передано PM/HR!")
    
    # 3. Автоматичне сповіщення у чат PM-ів
    pm_notification = (
        f"🚨 <b>Нова заявка!</b>\n\n"
        f"👤 <b>Співробітник:</b> {user_name} ({username})\n"
        f"📌 <b>Тип:</b> {req_type}\n"
        f"📅 <b>Дати:</b> {dates}\n"
        f"💬 <b>Причина:</b> {reason}"
    )
    await message.bot.send_message(chat_id=PM_CHAT_ID, text=pm_notification, parse_mode="HTML")
    await state.clear()