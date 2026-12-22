
from pathlib import Path

from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import DeclarativeBase, sessionmaker


# Database configuration

BASE_DIR = Path(__file__).resolve().parent

DATABASE_PATH = BASE_DIR / "medivision.db"

DATABASE_URL = f"sqlite:///{DATABASE_PATH.as_posix()}"


# Database engine

engine = create_engine(
    DATABASE_URL,
    connect_args={
        "check_same_thread": False,
        "timeout": 30,
    },
)


# Session factory

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False,
)


# Base model

class Base(DeclarativeBase):
    pass


# FastAPI database dependency

def get_db():

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()


# Initialize and migrate database

def initialize_database():

    # Register database models

    import models  # noqa: F401

    # Create tables for fresh installations

    Base.metadata.create_all(bind=engine)

    # Upgrade existing SQLite databases

    new_columns = {
        "image_hash": "VARCHAR(64)",
        "file_name": "VARCHAR(255)",
        "model_version": "VARCHAR(128)",
        "storage_key": "VARCHAR(36)",
        "original_format": "VARCHAR(10)",
        "gradcam_alpha": "FLOAT",
    }

    with engine.begin() as connection:

        inspector = inspect(connection)

        existing_columns = {
            column["name"]
            for column in inspector.get_columns("analyses")
        }

        for column_name, column_type in new_columns.items():

            if column_name not in existing_columns:

                connection.exec_driver_sql(
                    f"ALTER TABLE analyses "
                    f"ADD COLUMN {column_name} {column_type}"
                )

                print(f"Added column: {column_name}")

        # Prevent duplicate image/model combinations

        connection.exec_driver_sql(
            """
            CREATE UNIQUE INDEX IF NOT EXISTS
            uq_analysis_image_model
            ON analyses (image_hash, model_version)
            """
        )

    print("Database initialized successfully")
