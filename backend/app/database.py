from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.config import DATABASE_URL


# Create the connection between Python and PostgreSQL.
engine = create_engine(
    DATABASE_URL,
    echo=True
)


# Create database sessions for executing database operations.
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


# Base class used to define database tables.
Base = declarative_base()






