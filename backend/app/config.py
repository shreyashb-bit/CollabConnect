
import os
from pathlib import Path
from dotenv import load_dotenv

# Find backend folder
BASE_DIR = Path(__file__).resolve().parent.parent

# Load .env file
load_dotenv(BASE_DIR / ".env")


# DATABASE CONFIGURATION

DB_HOST = os.getenv("DB_HOST")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME")


# JWT CONFIGURATION

JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")

JWT_ALGORITHM = os.getenv(
    "JWT_ALGORITHM",
    "HS256"
)

ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
)


# BASIC VALIDATION

if not DB_HOST or not DB_USER or not DB_NAME:
    raise ValueError("Database configuration is missing!")

if not JWT_SECRET_KEY:
    raise ValueError("JWT secret key is missing!")
