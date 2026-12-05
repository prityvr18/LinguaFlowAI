from google import genai
from google.genai import types

from app.config import GEMINI_API_KEY
from contextlib import asynccontextmanager



GEMINI_MODEL = "gemini-3.5-transcribe-live"

@asynccontextmanager  # manage the aync
async def gemini_live_session():
    client = create_gemini_client()
    async with client.aio.live.connect(
        model = GEMINI_MODEL,
        config=get_transcription_config()
    ) as session:

        yield session



def create_gemini_client():
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY is missing from the .env file")

    return genai.Client(
        api_key=GEMINI_API_KEY,
        http_options=types.HttpOptions(
            api_version="v1beta"
        )
    )



def get_transcription_config():
    return types.LiveConnectConfig(
        response_modalities = ["TEXT"],
        input_audio_transcription= types.AudioTranscriptionConfig(
            language_codes = []
        )
    )

async def send_audio_chunk(session, audio_chunk: bytes):

    await session.send_realtime_input(
        audio=types.Blob(
            data = audio_chunk,
            mime_type="audio/pcm;rate=16000"
        )
    )

async def receive_transcripts(session):
    async for response in session.receive():
        server_content = response.server_content

        if not server_content:
            continue

        interim = server_content.interim_input_transcription
        final = server_content.input_transcription

        if interim and interim.text:
            yield {
                "type": "interim",
                "text": interim.text
            }

        if final and final.text:
            yield {
                "type": "final",
                "text": final.text
            }

async def end_audio_stream(session):

    await session.send_realtime_input(audio_stream_end=True)


                

    

        


