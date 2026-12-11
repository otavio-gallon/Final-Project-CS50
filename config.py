import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-in-production")
    DATABASE_PATH = Path(os.getenv("DATABASE_PATH", BASE_DIR / "instance" / "app.db"))
    SCHEMA_PATH = Path(os.getenv("SCHEMA_PATH", BASE_DIR / "schema.sql"))
    TIMEZONE_NAME = os.getenv("TIMEZONE_NAME", "America/Sao_Paulo")
    DEBUG = os.getenv("DEBUG", "False")
