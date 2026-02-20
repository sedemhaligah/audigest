from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from database.core import async_session_maker
from app.models.transcription_session import TranscriptionSession
from fastapi_users import FastAPIUsers
from app.models.user import User
from app.api.auth import fastapi_users

current_user = fastapi_users.current_user()

router = APIRouter(tags=["sessions"])

# GET all sessions for user
@router.get("/sessions")
async def get_sessions(user: User = Depends(current_user)):
    async with async_session_maker() as session:
        result = await session.execute(
            select(TranscriptionSession).where(TranscriptionSession.user_id == user.id)
        )
        sessions = result.scalars().all()
        return sessions

# DELETE a session
@router.delete("/sessions/{session_id}")
async def delete_session(session_id: int, user: User = Depends(current_user)):
    async with async_session_maker() as session:
        result = await session.execute(
            select(TranscriptionSession).where(
                TranscriptionSession.id == session_id,
                TranscriptionSession.user_id == user.id
            )
        )
        session_obj = result.scalar_one_or_none()
        if not session_obj:
            raise HTTPException(status_code=404, detail="Session not found")
        await session.delete(session_obj)
        await session.commit()
        return {"message": "Session deleted"}
