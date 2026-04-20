import os
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
NANO_BANANA_API_KEY = os.getenv("NANO_BANANA_API_KEY")
VEO3_API_KEY = os.getenv("VEO3_API_KEY")