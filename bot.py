import asyncio
import logging
import os
import aiosqlite
from aiohttp import web
from aiogram import Bot, Dispatcher
from config import BOT_TOKEN

# Спроба імпорту PM_CHAT_ID з config або з змінних оточення
try:
    from config import PM_CHAT_ID
except ImportError:
    PM_CHAT_ID = os.getenv("PM_CHAT_ID")

from database import init_db
from handlers import main_router

logging.basicConfig(level=logging.INFO)

# Глобальна ініціалізація бота, щоб він був доступний і у веб-сервері, і у Telegram
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
dp.include_router(main_router)

# Сховище станів для веб-сесій симулятора сайту
web_sessions = {}

async def handle_api_chat(request):
    headers = {
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Headers": "Content-Type",
        "Access-Control-Allow-Methods": "POST, OPTIONS"
    }

    if request.method == "OPTIONS":
        return web.Response(status=200, headers=headers)

    try:
        data = await request.json()
        user_msg = data.get("message", "").strip()
        session_id = data.get("session_id", "default_web_user")
        is_callback = data.get("is_callback", False)

        session = web_sessions.get(session_id, {"step": "MAIN_MENU"})
        step = session.get("step")

        # 1. Скасування або Повернення в меню
        if user_msg in ["Скасувати", "Назад у меню", "/start"]:
            web_sessions[session_id] = {"step": "MAIN_MENU"}
            return web.json_response({
                "reply": "Вітаю в IDEIL HR Bot! Пишіть 'старт' та оберіть необхідний розділ:",
                "is_edit": False,
                "buttons": ["📚 База знань", "📝 Подати на Day-off", "👥 Тимліди"]
            }, headers=headers)

        # 2. КРОК 1: Старт подачі Day-off
        if user_msg in ["📝 Подати на Day-off", "📝 Подати заявку"]:
            web_sessions[session_id] = {"step": "WAITING_DATE", "type": "Day-off"}
            return web.json_response({
                "reply": "<b>📝 Оформлення Day-off (Крок 1/2):</b>\nВведіть бажану дату відпочинку (наприклад, 15.12.2026):",
                "is_edit": False,
                "buttons": ["Скасувати"]
            }, headers=headers)

        # 3. КРОК 2: Введення дати -> Запит причини
        elif step == "WAITING_DATE":
            web_sessions[session_id]["date"] = user_msg
            web_sessions[session_id]["step"] = "WAITING_REASON"
            return web.json_response({
                "reply": f"Вказано дати: <b>{user_msg}</b>\n\n<b>Крок 2/2:</b> Вкажіть коротку причину (наприклад, сімейні обставини):",
                "is_edit": False,
                "buttons": ["Скасувати"]
            }, headers=headers)

        # 4. КРОК 3: Введення причини -> Завершення + Сповіщення HR
        elif step == "WAITING_REASON":
            date_val = session.get("date", "Не вказано")
            reason_val = user_msg
            
            web_sessions[session_id] = {"step": "MAIN_MENU"}

            # А) Збереження в SQLite
            try:
                async with aiosqlite.connect("bot_data.db") as db:
                    await db.execute(
                        "INSERT INTO requests (user_name, req_type, req_date, reason) VALUES (?, ?, ?, ?)",
                        ("Веб-користувач (Симулятор)", "Day-off", date_val, reason_val)
                    )
                    await db.commit()
            except Exception as db_err:
                logging.error(f"DB Insert Error: {db_err}")

            # Б) Надсилання реального повідомлення у Telegram-чат PM/HR
            if PM_CHAT_ID:
                try:
                    await bot.send_message(
                        PM_CHAT_ID,
                        f"🔔 <b>Нова заявка з веб-симулятора!</b>\n\n"
                        f"📌 <b>Тип:</b> Day-off\n"
                        f"📅 <b>Дата:</b> {date_val}\n"
                        f"💬 <b>Причина:</b> {reason_val}"
                        parse_mode="HTML"
                    )
                except Exception as tg_err:
                    logging.error(f"Telegram Send Error: {tg_err}")

            # В) Картка попереднього перегляду для сайту
            hr_notification_preview = (
                f"✅ <b>Заявку успішно оформлено!</b>\n"
                f"Запис внесено в базу SQLite.\n\n"
                f"────────────────────────\n"
                f"📥 <b>Сповіщення, яке щойно отримав HR / PM у Telegram:</b>\n\n"
                f"🔔 <b>[IDEIL HR BOT] Новий запит!</b>\n"
                f"👤 <b>Заявник:</b> User\n"
                f"📌 <b>Тип:</b> Day-off\n"
                f"📅 <b>Дати:</b> <code>{date_val}</code>\n"
                f"💬 <b>Причина:</b> <i>{reason_val}</i>\n"
                f"⚙️ <b>Статус:</b> 🟡 <code>Очікує підтвердження PM</code>"
            )

            return web.json_response({
                "reply": hr_notification_preview,
                "is_edit": False,
                "buttons": ["📚 База знань", "📝 Подати на Day-off", "👥 Тимліди"]
            }, headers=headers)

        # 5. БАЗА ЗНАНЬ (Головне меню та вкладені розділи з редагуванням в-місці)
        elif "База знань" in user_msg or user_msg == "⬅️ Назад до категорій":
            return web.json_response({
                "reply": "<b>📚 База знань та внутрішні регламенти ІДЕЙЛ</b>\n\nОбери потрібну категорію нижче, щоб отримати детальні інструкції:",
                "is_edit": True if is_callback else False,
                "inline_buttons": [
                    "🏢 Офіс & Графік",
                    "🛠 Git Flow & Стандарти",
                    "📋 Дейлі & Трекінг часу",
                    "🎓 Перші кроки стажиста"
                ],
                "buttons": ["📚 База знань", "📝 Подати на Day-off", "👥 Тимліди"]
            }, headers=headers)

        elif user_msg in ["🏢 Офіс & Графік", "🛠 Git Flow & Стандарти", "📋 Дейлі & Трекінг часу", "🎓 Перші кроки стажиста"]:
            kb_responses = {
                "🏢 Офіс & Графік": (
                    "<b>🏢 Офіс & Графік роботи:</b>\n\n"
                    "• <b>Wi-Fi:</b> <code>IDEIL_GUEST</code> (пароль: <code>ideil2026</code>)\n"
                    "• <b>Робочий день:</b> 09:00 - 18:00 (обід 13:00 - 14:00)\n"
                    "• <b>Офіс:</b> Доступ за картками-перепустками 24/7."
                ),
                "🛠 Git Flow & Стандарти": (
                    "<b>🛠 Git Flow ІДЕЙЛ:</b>\n\n"
                    "• <b>PR:</b> Створюємо суто в гілку <code>develop</code>\n"
                    "• <b>Коміти:</b> <code>feat: description</code> або <code>fix: description</code>\n"
                    "• <b>CI/CD:</b> Обов'язкова успішна збірка перед рев'ю."
                ),
                "📋 Дейлі & Трекінг часу": (
                    "<b>📋 Дейлі & Трекінг часу:</b>\n\n"
                    "• <b>Щоденні соди:</b> До 10:00 у загальний робочий чат\n"
                    "• <b>Логування:</b> Всі робочі години заносяться в Jira до 18:00."
                ),
                "🎓 Перші кроки стажиста": (
                    "<b>🎓 Перші кроки стажиста:</b>\n\n"
                    "1. Згенерувати SSH-ключі та додати в GitLab\n"
                    "2. Розгорнути локальне середовище за гайдом у Notion\n"
                    "3. Ознайомитися з «Правилом 30 хвилин» для вирішення блокерів."
                )
            }

            return web.json_response({
                "reply": kb_responses.get(user_msg, "Інформацію оновлено."),
                "is_edit": True,
                "inline_buttons": [
                    "🏢 Офіс & Графік",
                    "🛠 Git Flow & Стандарти",
                    "📋 Дейлі & Трекінг часу",
                    "🎓 Перші кроки стажиста",
                    "⬅️ Назад до категорій"
                ],
                "buttons": ["📚 База знань", "📝 Подати на Day-off", "👥 Тимліди"]
            }, headers=headers)

        # 6. ТИМЛІДИ ТА СТЕКИ (Головне меню та вкладені картки стеків з редагуванням в-місці)
        elif "Тимліди" in user_msg or user_msg == "👥 Тимліди":
            return web.json_response({
                "reply": "<b>👥 Тимліди та технічні напрямки ІДЕЙЛ</b>\n\nОбери потрібний напрямок розробки, щоб дізнатися деталі про стек, проєктний флоу та контакти тимліда:",
                "is_edit": True if is_callback else False,
                "inline_buttons": [
                    "🐍 Python / Backend",
                    "⚛️ Frontend (React / Next)",
                    "📱 Mobile (Flutter / iOS)",
                    "🎨 UI/UX Design",
                    "🧪 QA / Testing",
                    "📋 Всі контакти списком"
                ],
                "buttons": ["📚 База знань", "📝 Подати на Day-off", "👥 Тимліди"]
            }, headers=headers)

        elif user_msg in [
            "🐍 Python / Backend", 
            "⚛️ Frontend (React / Next)", 
            "📱 Mobile (Flutter / iOS)", 
            "🎨 UI/UX Design", 
            "🧪 QA / Testing", 
            "📋 Всі контакти списком"
        ]:
            stacks = {
                "🎨 UI/UX Design": (
                    "<b>🎨 UI/UX Design & Creative:</b>\n\n"
                    "• <b>Тимлід:</b> Олена (тг: @elena_design)\n"
                    "• <b>Основні інструменти:</b> Figma, Adobe CC (Photoshop, Illustrator), Principle, Zeplin\n"
                    "• <b>Компетенції:</b> Дизайн-системи, UX-дослідження, адаптивні макети, анімації інтерфейсів.\n"
                    "• <b>З чим звертатися:</b> Невизначеність у макетах Figma, експорт SVG/PNG асетів, UI-кіти компанії."
                ),
                "🐍 Python / Backend": (
                    "<b>🐍 Python / Backend:</b>\n\n"
                    "• <b>Тимлід:</b> Олександр (тг: @alex_dev)\n"
                    "• <b>Основний стек:</b> Python 3.14, Django, FastAPI, PostgreSQL, Redis, Docker\n"
                    "• <b>З чим звертатися:</b> Архітектура БД, складні API ендпоінти, інтеграція сервісів."
                ),
                "⚛️ Frontend (React / Next)": (
                    "<b>⚛️ Frontend (React / Next):</b>\n\n"
                    "• <b>Тимлід:</b> Максим (тг: @max_frontend)\n"
                    "• <b>Основний стек:</b> TypeScript, React, Next.js, Tailwind CSS, Redux Toolkit\n"
                    "• <b>З чим звертатися:</b> Оптимізація рендерингу, складний UI-стан, SSR."
                ),
                "📱 Mobile (Flutter / iOS)": (
                    "<b>📱 Mobile (Flutter / iOS):</b>\n\n"
                    "• <b>Тимлід:</b> Дмитро (тг: @dmitry_mobile)\n"
                    "• <b>Основний стек:</b> Flutter, Dart, Swift, REST API, Firebase\n"
                    "• <b>З чим звертатися:</b> Білди на iOS/Android, пуш-сповіщення, стан застосунку."
                ),
                "🧪 QA / Testing": (
                    "<b>🧪 QA & Quality Assurance:</b>\n\n"
                    "• <b>Тимлід:</b> Тетяна (тг: @tanya_qa)\n"
                    "• <b>Основний стек:</b> Postman, PyTest, Cypress, Selenium\n"
                    "• <b>З чим звертатися:</b> Складання тест-кейсів, репорт багів, автоматизоване тестування."
                ),
                "📋 Всі контакти списком": (
                    "<b>📋 Контакти тимлідів IDEIL:</b>\n\n"
                    "• <b>Python / Backend:</b> Олександр (@alex_dev)\n"
                    "• <b>Frontend:</b> Максим (@max_frontend)\n"
                    "• <b>Mobile:</b> Дмитро (@dmitry_mobile)\n"
                    "• <b>UI/UX Design:</b> Олена (@elena_design)\n"
                    "• <b>QA:</b> Тетяна (@tanya_qa)"
                )
            }

            return web.json_response({
                "reply": stacks.get(user_msg, "Інформацію оновлено."),
                "is_edit": True,
                "inline_buttons": [
                    "🐍 Python / Backend",
                    "⚛️ Frontend (React / Next)",
                    "📱 Mobile (Flutter / iOS)",
                    "🎨 UI/UX Design",
                    "🧪 QA / Testing",
                    "📋 Всі контакти списком"
                ],
                "buttons": ["📚 База знань", "📝 Подати на Day-off", "👥 Тимліди"]
            }, headers=headers)

        else:
            return web.json_response({
                "reply": f"Отримано: <i>{user_msg}</i>. Скористайтеся кнопками нижче:",
                "is_edit": False,
                "buttons": ["📚 База знань", "📝 Подати на Day-off", "👥 Тимліди"]
            }, headers=headers)

    except Exception as e:
        return web.json_response({"error": str(e)}, status=400, headers=headers)

async def handle_ping(request):
    return web.Response(text="Bot & API are running!")

async def start_web_server():
    app = web.Application()
    app.router.add_get("/", handle_ping)
    app.router.add_post("/api/chat", handle_api_chat)
    app.router.add_options("/api/chat", handle_api_chat)

    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.getenv("PORT", 8080))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()

async def main():
    await init_db()
    await start_web_server()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
