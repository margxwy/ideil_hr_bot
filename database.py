import aiosqlite

DB_NAME = "bot_data.db"

async def init_db():
    async with aiosqlite.connect(DB_NAME) as db:
        # Таблиця заявок (Day-off, Лікарняні)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                user_name TEXT,
                request_type TEXT,
                date_range TEXT,
                reason TEXT,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        # Таблиця бази знань / FAQ
        await db.execute("""
            CREATE TABLE IF NOT EXISTS faq (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT,
                question TEXT,
                answer TEXT
            )
        """)
        await db.commit()

async def add_request(user_id: int, user_name: str, req_type: str, dates: str, reason: str):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "INSERT INTO requests (user_id, user_name, request_type, date_range, reason) VALUES (?, ?, ?, ?, ?)",
            (user_id, user_name, req_type, dates, reason)
        )
        await db.commit()