from pathlib import Path

from dotenv import load_dotenv
from environs import Env

load_dotenv(Path(__file__).resolve().parents[1] / ".env")
env = Env()

BASE_URL = env.str("BASE_URL", default="https://qae-assignment-tau.vercel.app")
USER_ID = env.str("USER_ID", default="")  # candidate user id (never commit it)
HEADLESS = env.bool("HEADLESS", default=False)
API_COVERAGE_REPORTS_DISABLED = env.bool("API_COVERAGE_REPORTS_DISABLED", default=False)
