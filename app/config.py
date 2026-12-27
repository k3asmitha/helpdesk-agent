import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://helpdesk_app:helpdesk_app@localhost:5433/helpdesk")
EMPLOYEE_ID = os.getenv("DEMO_EMPLOYEE_ID", "E102")
MAX_DISTANCE = float(os.getenv("MAX_DISTANCE", "0.45"))  # cosine distance cut-off
