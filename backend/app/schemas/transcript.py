from pydantic import BaseModel, ConfigDict
from datetime import datetime


# WHAT: Define the structure for creating a transcript.
# WHY: The API needs transcript text when saving a new record.
class TranscriptCreate(BaseModel):

    transcript_text: str


# WHAT: Define the structure of a transcript returned by the API.
# WHY: The API should return the ID, transcript, and timestamps.
class TranscriptResponse(BaseModel):

    id: int
    transcript_text: str
    created_at: datetime
    updated_at: datetime | None = None

    # Allow Pydantic to read data directly from SQLAlchemy objects.
    model_config = ConfigDict(from_attributes=True)