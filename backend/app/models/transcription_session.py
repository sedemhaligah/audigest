from sqlalchemy import ForeignKey, DateTime, func, Text, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database.core import Base

class TranscriptionSession(Base):
    __tablename__ = "transcription_sessions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    filename: Mapped[str] = mapped_column(String(255))
    transcription: Mapped[str] = mapped_column(Text)
    translation: Mapped[str] = mapped_column(Text)
    summary: Mapped[str] = mapped_column(Text)
    created_at: Mapped[DateTime] = mapped_column(DateTime, default=func.now())

    user = relationship("User", back_populates="sessions")
