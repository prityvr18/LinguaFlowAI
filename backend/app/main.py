
# ============================================================
# 1. IMPORTS
# ============================================================

# WHAT: Import FastAPI components for HTTP and WebSocket handling.
from fastapi import FastAPI, WebSocket, WebSocketDisconnect

# WHAT: Import asyncio for managing concurrent audio and transcript tasks.
import asyncio

# WHAT: Import json for reading frontend WebSocket control messages.
import json

# WHAT: Import application configuration.
from app.config import APP_NAME, APP_VERSION

# WHAT: Import the transcript CRUD router.
from app.routes.transcripts import router as transcript_router

# WHAT: Import the database session factory.
from app.database import SessionLocal

# WHAT: Import the SQLAlchemy Transcript model.
from app.models.transcript import Transcript

# WHAT: Import Gemini Live transcription functions.
from app.services.transcription_service import (
    gemini_live_session,
    send_audio_chunk,
    receive_transcripts,
    end_audio_stream
)


# ============================================================
# 2. FASTAPI APPLICATION
# ============================================================

app = FastAPI(
    title=APP_NAME,
    description="Real-Time Multilingual AI Transcription",
    version=APP_VERSION
)

# WHAT: Register transcript CRUD endpoints.
# WHY: Allow the frontend and API clients to manage transcript history.
app.include_router(transcript_router)


# ============================================================
# 3. HOME ENDPOINT
# ============================================================

@app.get("/")
def home():
    return {
        "message": f"Welcome to {APP_NAME}!",
        "status": "Backend is running",
        "version": APP_VERSION
    }


# ============================================================
# 4. LIVE TRANSCRIPTION WEBSOCKET
# ============================================================

@app.websocket("/ws/transcribe")
async def transcribe_audio(websocket: WebSocket):

    # Accept the frontend WebSocket connection.
    await websocket.accept()

    print("WebSocket client connected!", flush=True)

    # Keep references to both asynchronous tasks.
    audio_task = None
    transcript_task = None

    try:

        # Establish a connection with Gemini Live.
        async with gemini_live_session() as session:

            print("Gemini Live session connected!", flush=True)

            # Track whether at least one final transcript was received.
            final_received = asyncio.Event()

            # Store all final transcript segments from Gemini.
            final_transcript_parts = []

            # ------------------------------------------------
            # 4.1 RECEIVE AUDIO FROM THE FRONTEND
            # ------------------------------------------------

            async def receive_audio():

                while True:

                    # Receive the next WebSocket message.
                    message = await websocket.receive()

                    # Handle frontend disconnection.
                    if message.get("type") == "websocket.disconnect":
                        raise WebSocketDisconnect(
                            code=message.get("code", 1000)
                        )

                    # Handle incoming microphone audio.
                    if message.get("bytes") is not None:

                        audio_chunk = message["bytes"]

                        if not audio_chunk:
                            continue

                        # Forward microphone audio to Gemini.
                        await send_audio_chunk(session, audio_chunk)

                    # Handle frontend control messages.
                    elif message.get("text") is not None:

                        control = json.loads(message["text"])

                        # Stop sending audio when recording ends.
                        if control.get("type") == "end_of_audio":

                            await end_audio_stream(session)

                            print("Audio input completed!")

                            break

            # ------------------------------------------------
            # 4.2 RECEIVE TRANSCRIPTS FROM GEMINI
            # ------------------------------------------------

            async def send_transcription():

                async for transcript in receive_transcripts(session):

                    # Send interim and final results to the frontend.
                    await websocket.send_json(transcript)

                    # Collect only completed transcript segments.
                    if transcript["type"] == "final":

                        final_transcript_parts.append(
                            transcript["text"]
                        )

                        final_received.set()

            # ------------------------------------------------
            # 4.3 START BOTH ASYNC TASKS
            # ------------------------------------------------

            audio_task = asyncio.create_task(receive_audio())

            transcript_task = asyncio.create_task(send_transcription())

            # Wait until either task finishes.
            done, pending = await asyncio.wait(
                [audio_task, transcript_task],
                return_when=asyncio.FIRST_COMPLETED
            )

            print("Audio task done:", audio_task.done())
            print("Transcript task done:", transcript_task.done())

            # Check whether either task failed.
            for task in done:

                if task.cancelled():
                    continue

                error = task.exception()

                if error is not None:
                    raise error

            # Check whether Gemini transcription ended first.
            if transcript_task in done:

                if not final_received.is_set():
                    raise RuntimeError(
                        "Transcription ended before receiving a final transcript."
                    )

            # Normally, the audio task finishes after the user stops recording.
            elif audio_task in done:

                try:

                    # WHAT: Wait for the first final transcript.
                    # WHY: Gemini's receiver may continue listening
                    # even after the audio input has ended.
                    await asyncio.wait_for(
                        final_received.wait(),
                        timeout=10
                    )

                    # WHAT: Allow time for additional final segments.
                    # WHY: One recording can produce multiple final segments.
                    await asyncio.sleep(1)

                except asyncio.TimeoutError:

                    print("Final transcription timed out!")
                    print("No final transcript received.")

            # ------------------------------------------------
            # 4.4 COMBINE FINAL TRANSCRIPT SEGMENTS
            # ------------------------------------------------

            # WHAT: Save when audio has finished and a final transcript arrived.
            # WHY: The transcript receiver does not need to finish completely.
            if (
                audio_task.done()
                and not audio_task.cancelled()
                and final_received.is_set()
            ):

                # Combine all final segments into one transcript.
                complete_transcript = " ".join(
                    final_transcript_parts
                ).strip()

                print(
                    "Complete final transcript:",
                    complete_transcript
                )

                # ------------------------------------------------
                # 4.5 SAVE COMPLETED TRANSCRIPT TO POSTGRESQL
                # ------------------------------------------------

                if complete_transcript:

                    # Create a database session.
                    db = SessionLocal()

                    try:

                        # Create a new transcript database record.
                        new_transcript = Transcript(
                            transcript_text=complete_transcript
                        )

                        # Add the record to the database session.
                        db.add(new_transcript)

                        # Permanently save the record.
                        db.commit()

                        # Retrieve generated database values.
                        db.refresh(new_transcript)

                        print("Transcript saved successfully!")
                        print("Transcript ID:", new_transcript.id)

                    except Exception as error:

                        # Undo the failed database transaction.
                        db.rollback()

                        print(
                            "Database save error:",
                            repr(error)
                        )

                    finally:

                        # Always close the database session.
                        db.close()

            else:

                print(
                    "Transcript not saved: "
                    "recording or transcription did not finish successfully."
                )

    # ========================================================
    # 5. ERROR HANDLING
    # ========================================================

    except WebSocketDisconnect:

        print("WebSocket client disconnected!")

    except Exception as error:

        print("WebSocket error:", repr(error))

    # ========================================================
    # 6. CLEANUP
    # ========================================================

    finally:

        # Collect tasks that were created.
        tasks = [
            task for task in (audio_task, transcript_task)
            if task is not None
        ]

        # Cancel any unfinished tasks.
        for task in tasks:

            if not task.done():
                task.cancel()

        # Wait for task cleanup.
        await asyncio.gather(
            *tasks,
            return_exceptions=True
        )

        print("WebSocket connection closed!")
