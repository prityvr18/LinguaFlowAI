
# WHAT: Import the database Base and engine.
# WHY: Base contains registered table definitions, and engine connects to PostgreSQL.
from app.database import Base, engine

# WHAT: Import the Transcript model.
# WHY: This registers the transcripts table definition with Base.metadata.
from app.models.transcript import Transcript


# WHAT: Create all registered tables that do not already exist.
# HOW: SQLAlchemy sends the required CREATE TABLE statements to PostgreSQL.
Base.metadata.create_all(bind=engine)

print("Database tables created successfully!")




