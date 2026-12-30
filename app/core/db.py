from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from pydantic_settings import BaseSettings, SettingsConfigDict


# Load environment variables
class Settings(BaseSettings):
    DATABASE_URL: str

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )


settings = Settings()


# Database URL
DATABASE_URL = settings.DATABASE_URL

print("Database URL:", DATABASE_URL)  # Debug


# Create engine
engine = create_engine(
    DATABASE_URL,
    connect_args={
        "check_same_thread": False
    } if DATABASE_URL.startswith("sqlite") else {}
)


# Session
LocalSession = sessionmaker(
    autoflush=False,
    autocommit=False,
    bind=engine
)


# FastAPI dependency
def get_session():
    db = LocalSession()

    try:
        yield db
    finally:
        db.close()


# Base model
Base = declarative_base()