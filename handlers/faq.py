from aiogram import Router, F, types
from keyboards.inline import get_faq_categories_kb

router = Router()

# Головний виклик бази знань з меню категорій
@router.message(F.text == "📚 База знань та Регламенти")
async def show_faq_menu(message: types.Message):
    text = (
        "<b>📚 База знань та внутрішні регламенти ІДЕЙЛ</b>\n\n"
        "Обери потрібну категорію нижче, щоб отримати детальні інструкції:"
    )
    await message.answer(text, reply_markup=get_faq_categories_kb(), parse_mode="HTML")


# 1. Категорія: Офіс та графік
@router.callback_query(F.data == "faq_office")
async def faq_office(callback: types.CallbackQuery):
    text = (
        "<b>🏢 Офіс & Робочий графік:</b>\n\n"
        "🌐 <b>Wi-Fi:</b>\n"
        "• Мережа: <code>IDEIL_GUEST</code> / <code>IDEIL_STAFF</code>\n"
        "• Пароль: <code>ideil2026</code>\n\n"
        "⏰ <b>Графік роботи:</b>\n"
        "• Основний час: 09:00 - 18:00 (обід з 13:00 до 14:00)\n"
        "• Гнучкий старт: за погодженням з PM можна починати з 08:30 до 10:00\n\n"
        "☕ <b>Зона відпочинку та кухня:</b>\n"
        "• Кава-машина, чай, снеки — вільно на кухні 2-го поверху.\n"
        "• Дотримуємося чистоти та миємо за собою посуд."
    )
    await callback.message.edit_text(text, reply_markup=get_faq_categories_kb(), parse_mode="HTML")
    await callback.answer()


# 2. Категорія: Git Flow та кодинг-стандарти
@router.callback_query(F.data == "faq_git")
async def faq_git(callback: types.CallbackQuery):
    text = (
        "<b>🛠 Git Flow & Стандарти розробки:</b>\n\n"
        "📌 <b>Назви гілок:</b>\n"
        "• <code>feature/назва-задачі</code> — новий функціонал\n"
        "• <code>fix/опис-бага</code> — виправлення помилок\n\n"
        "📝 <b>Формат комитів (Conventional Commits):</b>\n"
        "• <code>feat: додав авторизацію через Telegram</code>\n"
        "• <code>fix: виправив помилку валидації формату HTML</code>\n"
        "• <code>docs: оновив README проєкту</code>\n\n"
        "🔍 <b>Code Review:</b>\n"
        "• Пушити в <code>main</code> напряму <b>заборонено</b>!\n"
        "• Створюй Pull Request у гілку <code>develop</code> та ставь у рев'юери свого тимліда."
    )
    await callback.message.edit_text(text, reply_markup=get_faq_categories_kb(), parse_mode="HTML")
    await callback.answer()


# 3. Категорія: Робочі процеси та трекінг
@router.callback_query(F.data == "faq_processes")
async def faq_processes(callback: types.CallbackQuery):
    text = (
        "<b>📋 Робочі процеси & Звітність:</b>\n\n"
        "🗣 <b>Дейлі-мітинги (Daily Standup):</b>\n"
        "• Щодня о 10:00 з командою проєкту.\n"
        "• Готуй коротку відповідь: що зроблено вчора, що робиш сьогодні, чи є заблоковані задачі.\n\n"
        "⏱ <b>Трекінг часу:</b>\n"
        "• Усі відпрацьовані години логуємо в таск-менеджер до 18:00 щодня.\n"
        "• Описуй задачі зрозуміло (не 'кодив', а 'імплементація FSM для заявок')."
    )
    await callback.message.edit_text(text, reply_markup=get_faq_categories_kb(), parse_mode="HTML")
    await callback.answer()


# 4. Категорія: Перші кроки стажиста
@router.callback_query(F.data == "faq_onboarding")
async def faq_onboarding(callback: types.CallbackQuery):
    text = (
        "<b>🎓 Перші кроки для стажистів та новачків:</b>\n\n"
        "1️⃣ Отримай SSH-ключі та доступи до корпоративного GitHub/GitLab у системного адміністратора.\n"
        "2️⃣ Розгорни локальне середовище за інструкцією з <code>README.md</code> проєкту.\n"
        "3️⃣ Ознайомся з дошкою задач у Notion/Jira.\n\n"
        "💡 <b>Правило 30 хвилин:</b> Якщо застряг(-ла) над технічною проблемами більше ніж на 30 хвилин і пошук у Google не допомагає — не бійся ставити питання ментору або тимліду!"
    )
    await callback.message.edit_text(text, reply_markup=get_faq_categories_kb(), parse_mode="HTML")
    await callback.answer()