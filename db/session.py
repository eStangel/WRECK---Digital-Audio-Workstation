import os
from dotenv import load_dotenv
from sqlmodel import create_engine, Session, SQLModel
from db.models import Project, Track, Clip, User

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL not found")

if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

engine = create_engine(DATABASE_URL, echo=True)


def get_session():
    with Session(engine) as session:
        yield session


def create_tables():
    SQLModel.metadata.create_all(engine)


def test_connection():
    with engine.connect() as conn:
        conn.exec_driver_sql("SELECT 1")
        print("Database connection successful!")


if __name__ == "__main__":
    create_tables()