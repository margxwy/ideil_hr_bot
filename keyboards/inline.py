from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def get_request_type_kb():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🌴 Day-off", callback_data="req_day_off")],
            [InlineKeyboardButton(text="🤒 Лікарняний", callback_data="req_sick")],
            [InlineKeyboardButton(text="❌ Скасувати", callback_data="req_cancel")]
        ]
    )

def get_faq_categories_kb():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🏢 Офіс & Графік", callback_data="faq_office")],
            [InlineKeyboardButton(text="🛠 Git Flow & Стандарти", callback_data="faq_git")],
            [InlineKeyboardButton(text="📋 Дейлі & Трекінг часу", callback_data="faq_processes")],
            [InlineKeyboardButton(text="🎓 Перші кроки стажиста", callback_data="faq_onboarding")]
        ]
    )

def get_team_leads_kb():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🐍 Python / Backend", callback_data="lead_backend")],
            [InlineKeyboardButton(text="⚛️ Frontend (React / Next)", callback_data="lead_frontend")],
            [InlineKeyboardButton(text="📱 Mobile (Flutter / iOS)", callback_data="lead_mobile")],
            [InlineKeyboardButton(text="🎨 UI/UX Design", callback_data="lead_design")],
            [InlineKeyboardButton(text="🧪 QA / Testing", callback_data="lead_qa")],
            [InlineKeyboardButton(text="📋 Всі контакти списком", callback_data="lead_all")]
        ]
    )