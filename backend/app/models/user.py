from fastapi_users_db_sqlalchemy import SQLAlchemyBaseUserTable
from sqlalchemy import Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database.core import Base
from fastapi_users import schemas


class User(SQLAlchemyBaseUserTable[int], Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    sessions = relationship("TranscriptionSession", back_populates="user", cascade="all, delete-orphan", passive_deletes=True) #passive delete deltes the children and parent (on delete cascade) without issuing separate deletes


class UserRead(schemas.BaseUser[int]):
    pass

class UserUpdate(schemas.BaseUserUpdate):
    pass

class UserCreate(schemas.BaseUserCreate):
    pass
