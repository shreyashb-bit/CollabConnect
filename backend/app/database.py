
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from sqlalchemy.engine import URL

from app.config import (
    DB_HOST,
    DB_USER,
    DB_PASSWORD,
    DB_NAME
)


# 1. Database URL

DATABASE_URL = URL.create(
    drivername="mysql+pymysql",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    database=DB_NAME
)


# 2. Create Database Engine

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True
)


# 3. Create Base Class

class Base(DeclarativeBase):
    pass


# 4. Create Database Session

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


# 5. Database Dependency

def get_db():

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()
