from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
import os

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """
    This function gives us a database connection.
    FastAPI calls this automatically for every request that needs DB access.
    The 'finally' block makes sure we always close the connection after use.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
