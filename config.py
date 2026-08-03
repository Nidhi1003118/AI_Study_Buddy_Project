import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# ----------------------------
# PATHS
# ----------------------------

BASE_DIR = Path(__file__).resolve().parent

DATABASE_PATH = BASE_DIR / "study_buddy.db"

ASSETS_DIR = BASE_DIR / "assets"

LOGO_PATH = ASSETS_DIR / "logo.png"

AVATAR_PATH = ASSETS_DIR / "avatar.png"

# ----------------------------
# APP
# ----------------------------

APP_NAME = "AI Study Buddy"

PAGE_TITLE = "🤖 AI Study Buddy"

PAGE_ICON = "🤖"

LAYOUT = "wide"

# ----------------------------
# GROQ
# ----------------------------

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

MODEL_NAME = "llama-3.3-70b-versatile"

# ----------------------------
# USER
# ----------------------------

DEFAULT_LEVEL = "Beginner"

DEFAULT_INTEREST = "Artificial Intelligence"

DEFAULT_PROFILE_IMAGE = str(AVATAR_PATH)

# ----------------------------
# CHAT
# ----------------------------

MAX_CHAT_HISTORY = 100

# ----------------------------
# QUIZ
# ----------------------------

TOTAL_QUESTIONS = 10

# ----------------------------
# PDF
# ----------------------------

MAX_SUMMARY_LENGTH = 1000

MAX_PDF_SIZE_MB = 20

# ----------------------------
# THEME
# ----------------------------

PRIMARY_COLOR = "#3B82F6"

BACKGROUND_COLOR = "#0F172A"

CARD_COLOR = "#1E293B"

TEXT_COLOR = "#FFFFFF"