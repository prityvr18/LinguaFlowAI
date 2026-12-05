# WHAT: Import Generator for defining a function that yields a database session.
from collections.abc import Generator

# WHAT: Import SQLAlchemy's Session type.
from sqlalchemy.orm import Session

# WHAT: Import our configured database session factory.
from app.database import SessionLocal


# WHAT: Provide a database session to an API request.
# WHY: Each request needs a session to communicate with PostgreSQL.
def get_db() -> Generator[Session, None, None]:

    # Create a new database session.
    db = SessionLocal()

    try:
        # Provide the session to the API endpoint.
        yield db

    finally:
        # Close the session after the request finishes.
        db.close()