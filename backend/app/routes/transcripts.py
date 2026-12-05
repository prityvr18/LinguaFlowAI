
# WHAT: Import FastAPI tools for creating API routes and handling errors.
from fastapi import APIRouter, Depends, HTTPException, status

# WHAT: Import SQLAlchemy Session for database operations.
from sqlalchemy.orm import Session

# WHAT: Import our database session dependency.
from app.dependencies import get_db

# WHAT: Import the Transcript database model.
from app.models.transcript import Transcript

# WHAT: Import the schemas for validating API data.
from app.schemas.transcript import TranscriptCreate, TranscriptResponse


# WHAT: Create a separate router for transcript-related endpoints.
router = APIRouter(
    prefix="/transcripts",
    tags=["Transcripts"]
)


# ==========================================
# CREATE: Save a new transcript
# ==========================================

# WHAT: Create a new transcript record in PostgreSQL.
# WHY: This endpoint saves transcript text submitted by the frontend.
@router.post(
    "/",
    response_model=TranscriptResponse,
    status_code=status.HTTP_201_CREATED
)
def create_transcript(
    transcript: TranscriptCreate,
    db: Session = Depends(get_db)
):

    # Convert validated API data into a database object.
    new_transcript = Transcript(
        transcript_text=transcript.transcript_text
    )

    # Add the new record to the database session.
    db.add(new_transcript)

    # Save the record permanently in PostgreSQL.
    db.commit()

    # Fetch generated ID and timestamp values.
    db.refresh(new_transcript)

    # Return the saved transcript.
    return new_transcript


# ==========================================
# READ ALL: Retrieve transcript history
# ==========================================

# WHAT: Retrieve all saved transcripts.
# WHY: Users need to see their transcription history.
@router.get("/", response_model=list[TranscriptResponse])
def get_transcripts(db: Session = Depends(get_db)):

    # Fetch all records, newest first.
    transcripts = (
        db.query(Transcript)
        .order_by(Transcript.created_at.desc())
        .all()
    )

    # Return the retrieved records.
    return transcripts


# ==========================================
# READ ONE: Retrieve a specific transcript
# ==========================================

# WHAT: Retrieve one transcript using its unique ID.
# WHY: Users may want to view a specific transcription.
@router.get("/{transcript_id}", response_model=TranscriptResponse)
def get_transcript(
    transcript_id: int,
    db: Session = Depends(get_db)
):

    # Search PostgreSQL for the requested transcript.
    transcript = db.query(Transcript).filter(
        Transcript.id == transcript_id
    ).first()

    # Return HTTP 404 if the transcript does not exist.
    if transcript is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transcript not found"
        )

    # Return the matching transcript.
    return transcript


# ==========================================
# UPDATE: Edit an existing transcript
# ==========================================

# WHAT: Update an existing transcript using its ID.
# WHY: Users may need to correct transcription mistakes.
@router.put("/{transcript_id}", response_model=TranscriptResponse)
def update_transcript(
    transcript_id: int,
    transcript_data: TranscriptCreate,
    db: Session = Depends(get_db)
):

    # Find the transcript that needs to be updated.
    transcript = db.query(Transcript).filter(
        Transcript.id == transcript_id
    ).first()

    # Return HTTP 404 if the transcript does not exist.
    if transcript is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transcript not found"
        )

    # Replace the old text with the new text.
    transcript.transcript_text = transcript_data.transcript_text

    # Save the updated transcript in PostgreSQL.
    db.commit()

    # Refresh the object with the latest database values.
    db.refresh(transcript)

    # Return the updated transcript.
    return transcript


# ==========================================
# DELETE: Remove a transcript
# ==========================================

# WHAT: Delete a transcript using its unique ID.
# WHY: Users should be able to remove saved transcripts.
@router.delete(
    "/{transcript_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_transcript(
    transcript_id: int,
    db: Session = Depends(get_db)
):

    # Find the transcript that needs to be deleted.
    transcript = db.query(Transcript).filter(
        Transcript.id == transcript_id
    ).first()

    # Return HTTP 404 if the transcript does not exist.
    if transcript is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transcript not found"
        )

    # Mark the transcript for deletion.
    db.delete(transcript)

    # Permanently apply the deletion in PostgreSQL.
    db.commit()
