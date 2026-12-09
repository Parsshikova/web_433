from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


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
    role: str
    message: str
    created_at: datetime

    class Config:
        from_attributes = True
