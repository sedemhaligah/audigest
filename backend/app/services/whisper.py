from openai import OpenAI
import os
from tempfile import NamedTemporaryFile
from fastapi import UploadFile

BASE_URL = os.getenv("MYLAB_BASE_URL", "https://models.mylab.th-luebeck.dev/v1")
API_KEY  = os.getenv("MYLAB_API_KEY", "dummy_key")
client = OpenAI(base_url=BASE_URL, api_key=API_KEY)

async def transcribe_audio(file: UploadFile):
    # Save the uploaded audio temporarily
    with NamedTemporaryFile(delete=False, suffix=".mp3") as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name

    # Open the saved file and call the transcription endpoint
    with open(tmp_path, "rb") as audio_file:
        transcript = client.audio.transcriptions.create(
            model="whisper-3-large",
            file=audio_file
        )
    return transcript.text
