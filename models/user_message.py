from db import Base
from sqlalchemy import Column, Integer, DateTime, ForeignKey, Text, String
from sqlalchemy.orm import relationship

from datetime import datetime


class UserMessage(Base):
    __tablename__ = "user_messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer, ForeignKey("user_sessions.id"), nullable=False, index=True)
    role = Column(String(20), nullable=False, default="user")  # "user" или "assistant"
    message = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.now, nullable=False)

    session = relationship("UserSession", back_populates="messages")
