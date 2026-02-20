from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException
from ..services.whisper import transcribe_audio
from ..services.llama import translate_text, summarize_text
from database.core import async_session_maker
from app.models.transcription_session import TranscriptionSession
from app.models.user import User
from app.api.auth import fastapi_users  

router = APIRouter()
current_user = fastapi_users.current_user(optional=True)  # allow guest usage

@router.post("/upload-audio")
async def upload_audio(
    file: UploadFile = File(...),
    language: str = Form(...),
    user: User | None = Depends(current_user)
):
    transcription = await transcribe_audio(file)
    translation = await translate_text(transcription, language)
    summary = await summarize_text(translation)

    #Save to DB if user is logged in
    if user:
        async with async_session_maker() as session:
            session_obj = TranscriptionSession(
                user_id=user.id,
                filename=file.filename,
                transcription=transcription,
                translation=translation,
                summary=summary
            )
            session.add(session_obj)
            await session.commit()

    return {
        "transcription": transcription,
        "translation": translation,
        "summary": summary
    }
