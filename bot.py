import asyncio
import logging
import os
import aiosqlite
from aiohttp import web
from aiogram import Bot, Dispatcher
from config import BOT_TOKEN
from database import init_db
from handlers import main_router
from bot import bot, PM_CHAT_ID  # Імпортуємо ваш екземпляр бота та ID чату

# Сховище станів для веб-сесій (замість FSM Context Telegram)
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

        # Отримуємо поточний стан веб-користувача
        session = web_sessions.get(session_id, {"step": "MAIN_MENU"})
        step = session.get("step")

        # 1. Скасування або Повернення в меню
        if user_msg in ["Скасувати", "Назад у меню", "/start"]:
            web_sessions[session_id] = {"step": "MAIN_MENU"}
            return web.json_response({
                "reply": "Вітаю в IDEIL HR Bot! Оберіть необхідний розділ:",
                "buttons": ["📚 База знань", "📝 Подати на Day-off", "👥 Тимліди"]
            }, headers=headers)

        # 2. КРОК 1: Старт подачі Day-off
        if user_msg == "📝 Подати на Day-off":
            web_sessions[session_id] = {"step": "WAITING_DATE", "type": "Day-off"}
            return web.json_response({
                "reply": "<b>📝 Оформлення Day-off (Крок 1/2):</b>\nВведіть бажану дату відпочинку (наприклад, 15.12.2026):",
                "buttons": ["Скасувати"]
            }, headers=headers)

        # 3. КРОК 2: Введення дати -> Запит причини
        elif step == "WAITING_DATE":
            web_sessions[session_id]["date"] = user_msg
            web_sessions[session_id]["step"] = "WAITING_REASON"
            return web.json_response({
                "reply": f"Дата: <b>{user_msg}</b>\n\n<b>Крок 2/2:</b> Вкажіть коротку причину (наприклад, сімейні обставини):",
                "buttons": ["Скасувати"]
            }, headers=headers)

        # 4. КРОК 3: Введення причини -> Завершення та демонстрація сповіщення HR
        elif step == "WAITING_REASON":
            date_val = session.get("date", "Не вказано")
            reason_val = user_msg
            
            # Скидаємо стан FSM у головне меню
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
                print(f"DB Insert Error: {db_err}")

            # Б) Надсилання реального повідомлення у ваш Telegram-чат PM/HR
            try:
                await bot.send_message(
                    PM_CHAT_ID,
                    f"🔔 <b>Нова заявка з веб-симулятора!</b>\n\n"
                    f"📌 <b>Тип:</b> Day-off\n"
                    f"📅 <b>Дата:</b> {date_val}\n"
                    f"💬 <b>Причина:</b> {reason_val}"
                )
            except Exception as tg_err:
                print(f"Telegram Send Error: {tg_err}")

            # В) Формування відповіді для симулятора на сайті (із показом картки HR-сповіщення)
            hr_notification_preview = (
                f"✅ <b>Заявку успішно оформлено!</b>\n"
                f"Запис внесено в базу SQLite.\n\n"
                f"────────────────────────\n"
                f"📥 <b>Сповіщення, яке щойно отримав HR / PM у Telegram:</b>\n\n"
                f"🔔 <b>[IDEIL HR BOT] Новий запит!</b>\n"
                f"👤 <b>Заявник:</b> Олександр (Python Intern)\n"
                f"📌 <b>Тип:</b> Day-off\n"
                f"📅 <b>Дата:</b> <code>{date_val}</code>\n"
                f"💬 <b>Причина:</b> <i>{reason_val}</i>\n"
                f"⚙️ <b>Статус:</b> 🟡 <code>Очікує підтвердження PM</code>"
            )

            return web.json_response({
                "reply": hr_notification_preview,
                "buttons": ["📚 База знань", "📝 Подати на Day-off", "👥 Тимліди"]
            }, headers=headers)

    except Exception as e:
        return web.json_response({"error": str(e)}, status=400, headers=headers)
logging.basicConfig(level=logging.INFO)

# Легкий фейковий веб-сервер для Render
async def handle_ping(request):
    return web.Response(text="Bot is running!")

async def start_web_server():
    app = web.Application()
    app.router.add_get("/", handle_ping)
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.getenv("PORT", 8080))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()

async def main():
    await init_db()
    
    # Запускаємо веб-сервер для Render у фоні
    await start_web_server()
    
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()
    dp.include_router(main_router)
    
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
