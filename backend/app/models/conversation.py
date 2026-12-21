
from datetime import datetime, timezone

from sqlalchemy import (
    DateTime, ForeignKey, Integer, JSON, String, Text
)
from sqlalchemy.orm import relationship, mapped_column

from app.database.db import Base


def utc_now():
    return datetime.now(timezone.utc)


class Conversation(Base):
    __tablename__ = "conversations"

    id = mapped_column(Integer, primary_key=True)

    user_id = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    title = mapped_column(String(200), nullable=True)

    created_at = mapped_column(
        DateTime(timezone=True), default=utc_now
    )

    messages = relationship(
        "ConversationMessage",
        back_populates="conversation",
        cascade="all, delete-orphan"
    )


class ConversationMessage(Base):
    __tablename__ = "conversation_messages"

    id = mapped_column(Integer, primary_key=True)

    conversation_id = mapped_column(
        Integer,
        ForeignKey("conversations.id", ondelete="CASCADE"),
        nullable=False
    )

    role = mapped_column(String(30), nullable=False)
    content = mapped_column(Text, nullable=False)

    tool_trace = mapped_column(JSON, default=list, nullable=False)

    created_at = mapped_column(
        DateTime(timezone=True), default=utc_now
    )

    conversation = relationship(
        "Conversation", back_populates="messages"
    )


class UserPreference(Base):
    __tablename__ = "user_preferences"

    id = mapped_column(Integer, primary_key=True)

    user_id = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    preference_key = mapped_column(String(100), nullable=False)
    preference_value = mapped_column(JSON, nullable=False)

    updated_at = mapped_column(
        DateTime(timezone=True), default=utc_now,
        onupdate=utc_now
    )
