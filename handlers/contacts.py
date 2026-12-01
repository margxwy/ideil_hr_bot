from aiogram import Router, F, types
from keyboards.inline import get_team_leads_kb

router = Router()

# Головне меню вибору напрямків
@router.message(F.text == "👥 Тимліди та Стеки")
async def show_contacts_menu(message: types.Message):
    text = (
        "<b>👥 Тимліди та технічні напрямки ІДЕЙЛ</b>\n\n"
        "Обери потрібний напрямок розробки, щоб дізнатися деталі про стек, проєктний флоу та контакти тимліда:"
    )
    await message.answer(text, reply_markup=get_team_leads_kb(), parse_mode="HTML")


# 1. Backend
@router.callback_query(F.data == "lead_backend")
async def lead_backend(callback: types.CallbackQuery):
    text = (
        "<b>🐍 Backend-напрямок (Python / PHP):</b>\n\n"
        "• <b>Тимлід:</b> Олександр (тг:alex_dev)\n"
        "• <b>Основний стек:</b> Python 3.11+, Django, FastAPI, Yii2, PostgreSQL, Redis, Celery, Docker\n"
        "• <b>Компетенції:</b> Архітектура DB, розробка REST API, асинхронні таски, Telegram-боти.\n"
        "• <b>З чим звертатися:</b> Складнощі з ORM/SQL, деплой на staging, створення ендпоінтів, доступи до серверів.\n\n"
        "<i>💬 Звертатися в особисті Telegram або шукай у 304 кабінеті!</i>"
    )
    await callback.message.edit_text(text, reply_markup=get_team_leads_kb(), parse_mode="HTML")
    await callback.answer()


# 2. Frontend
@router.callback_query(F.data == "lead_frontend")
async def lead_frontend(callback: types.CallbackQuery):
    text = (
        "<b>⚛️ Frontend-напрямок:</b>\n\n"
        "• <b>Тимлід:</b> Максим (тг:max_frontend)\n"
        "• <b>Основний стек:</b> React 18, TypeScript, Next.js, Redux Toolkit, Tailwind CSS, Vite\n"
        "• <b>Компетенції:</b> Верстка адаптивних інтерфейсів, SPA/SSR, оптимізація продуктивності.\n"
        "• <b>З чим звертатися:</b> Питання по UI-компонентах, робота зі станом (Redux), інтеграція API, оптимізація білдів.\n\n"
        "<i>💬 Для термінових питань — Telegram або чат #frontend-devs.</i>"
    )
    await callback.message.edit_text(text, reply_markup=get_team_leads_kb(), parse_mode="HTML")
    await callback.answer()


# 3. Mobile
@router.callback_query(F.data == "lead_mobile")
async def lead_mobile(callback: types.CallbackQuery):
    text = (
        "<b>📱 Mobile-напрямок (Flutter / iOS):</b>\n\n"
        "• <b>Тимлід:</b> Дмитро (тг:dmitry_mobile)\n"
        "• <b>Основний стек:</b> Flutter, Dart, Swift, REST API, Firebase, App Store & Google Play Console\n"
        "• <b>Компетенції:</b> Кросплатформна мобільна розробка, нативні модулі, публікація додатків.\n"
        "• <b>З чим звертатися:</b> Проблеми зі збіркою під iOS/Android, сертифікати розробника, Push-сповіщення."
    )
    await callback.message.edit_text(text, reply_markup=get_team_leads_kb(), parse_mode="HTML")
    await callback.answer()


# 4. Design
@router.callback_query(F.data == "lead_design")
async def lead_design(callback: types.CallbackQuery):
    text = (
        "<b>🎨 UI/UX Design & Creative:</b>\n\n"
        "• <b>Тимлід:</b> Олена (тг:elena_design)\n"
        "• <b>Основні інструменти:</b> Figma, Adobe CC (Photoshop, Illustrator), Principle, Zeplin\n"
        "• <b>Компетенції:</b> Дизайн-системи, UX-дослідження, адаптивні макети, анімації інтерфейсів.\n"
        "• <b>З чим звертатися:</b> Невизначеність у макетах Figma, експорт SVG/PNG асетів, UI-кіти компанії."
    )
    await callback.message.edit_text(text, reply_markup=get_team_leads_kb(), parse_mode="HTML")
    await callback.answer()


# 5. QA
@router.callback_query(F.data == "lead_qa")
async def lead_qa(callback: types.CallbackQuery):
    text = (
        "<b>🧪 QA / Quality Assurance:</b>\n\n"
        "• <b>Тимлід:</b> Ірина (тг:ira_qa)\n"
        "• <b>Основний стек:</b> Manual Testing, Postman, PyTest, Selenium, Charles Proxy\n"
        "• <b>Компетенції:</b> Функціональне та авто-тестування, складання чеклистів і баг-репортів.\n"
        "• <b>З чим звертатися:</b> Перевірка фічі перед мейджом у master, підготовка тестових даних, специфікація API."
    )
    await callback.message.edit_text(text, reply_markup=get_team_leads_kb(), parse_mode="HTML")
    await callback.answer()


# 6. Загальний список
@router.callback_query(F.data == "lead_all")
async def lead_all(callback: types.CallbackQuery):
    text = (
        "<b>📋 Загальний список тимлідів ІДЕЙЛ:</b>\n\n"
        "• <b>Backend:</b> Олександр (тг:alex_dev)\n"
        "• <b>Frontend:</b> Максим (тг:max_frontend)\n"
        "• <b>Mobile:</b> Дмитро (тг:dmitry_mobile)\n"
        "• <b>Design:</b> Олена (тг:elena_design)\n"
        "• <b>QA:</b> Ірина (тг:ira_qa)\n\n"
        "<i>💡 Натисніть на конкретний напрямок вище, щоб відкрити стек і зону відповідальності.</i>"
    )
    await callback.message.edit_text(text, reply_markup=get_team_leads_kb(), parse_mode="HTML")
    await callback.answer()