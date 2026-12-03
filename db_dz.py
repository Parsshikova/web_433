from datetime import datetime
from typing import List, Optional

from fastapi import FastAPI, APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import declarative_base, relationship

# --- База и сессии ---
DATABASE_URL = "sqlite+aiosqlite:///./chat.db"

engine = create_async_engine(DATABASE_URL, echo=True)
Base = declarative_base()

async_session_factory = async_sessionmaker(engine, expire_on_commit=False)

async def get_session() -> AsyncSession:
    async with async_session_factory() as session:
        yield session


# --- Модели БД ---
class UserSession(Base):
    __tablename__ = "user_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    messages = relationship(
        "UserMessage",
        back_populates="session",
        cascade="all, delete-orphan",
    )


class UserMessage(Base):
    __tablename__ = "user_messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer, ForeignKey("user_sessions.id"), nullable=False, index=True)
    message = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    session = relationship("UserSession", back_populates="messages")


# --- Схемы (Pydantic) ---
class NewSession(BaseModel):
    # сессия создаётся без параметров
    pass


class SessionResponse(BaseModel):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class NewMessage(BaseModel):
    session_id: int
    message: str = Field(..., min_length=1, max_length=10000)


class MessageResponse(BaseModel):
    id: int
    session_id: int
    message: str
    created_at: datetime

    class Config:
        from_attributes = True


# --- Роутер ---
router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/session", response_model=SessionResponse)
async def new_session(data: NewSession, db: AsyncSession = Depends(get_session)):
    session = UserSession()
    db.add(session)
    await db.commit()
    await db.refresh(session)
    return session


@router.get("/session", response_model=List[SessionResponse])
async def get_sessions(db: AsyncSession = Depends(get_session)):
    result = await db.execute(select(UserSession).order_by(UserSession.created_at))
    return result.scalars().all()


@router.post("/message", response_model=MessageResponse)
async def create_message(data: NewMessage, db: AsyncSession = Depends(get_session)):
    # проверка существования сессии
    session = await db.get(UserSession, data.session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Session not found")

    message = UserMessage(session_id=data.session_id, message=data.message)
    db.add(message)
    await db.commit()
    await db.refresh(message)
    return message


@router.get("/message", response_model=List[MessageResponse])
async def get_history(session_id: int, db: AsyncSession = Depends(get_session)):
    result = await db.execute(
        select(UserMessage)
        .where(UserMessage.session_id == session_id)
        .order_by(UserMessage.created_at)
    )
    return result.scalars().all()


# --- Приложение ---
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(lifespan=lifespan)
app.include_router(router)
