
# WHAT: Import SQLAlchemy tools for defining database columns.
# WHY: We need to define the structure and data types of our transcript table.
from sqlalchemy import Column, Integer, Text, DateTime
from sqlalchemy.sql import func

# WHAT: Import Base from our database configuration.
# WHY: Every database model inherits from Base.
from app.database import Base


# WHAT: Define the Transcript database model.
# WHY: This model represents one completed recording in our application.
class Transcript(Base):

    # WHAT: Specify the actual PostgreSQL table name.
    __tablename__ = "transcripts"

    # WHAT: Create a unique ID for every saved transcript.
    # WHY: We need a unique identifier to retrieve, update, or delete a record.
    id = Column(Integer, primary_key=True, index=True)

    # WHAT: Store the complete recognized speech.
    # WHY: A transcript can contain long text, so we use Text instead of a limited-length string.
    transcript_text = Column(Text, nullable=False)

    # WHAT: Store when the transcript was first created.
    # WHY: Users may want to see their transcription history chronologically.
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # WHAT: Store when the transcript was last updated.
    # WHY: We need to track edits made by users.
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )
