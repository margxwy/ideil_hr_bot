import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
PM_CHAT_ID = int(os.getenv("PM_CHAT_ID"))