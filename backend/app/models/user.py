
from datetime import datetime, timezone

from sqlalchemy import (
    Boolean, DateTime, ForeignKey, Integer,
    String, JSON
)
from sqlalchemy.orm import relationship, mapped_column

from app.database.db import Base


def utc_now():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = mapped_column(Integer, primary_key=True, index=True)
    email = mapped_column(String(255), unique=True, nullable=False, index=True)
    password_hash = mapped_column(String(255), nullable=False)
    is_active = mapped_column(Boolean, default=True, nullable=False)
    created_at = mapped_column(DateTime(timezone=True), default=utc_now)

    profile = relationship(
        "UserProfile", back_populates="user",
        uselist=False, cascade="all, delete-orphan"
    )
    cart = relationship(
        "Cart", back_populates="user",
        uselist=False, cascade="all, delete-orphan"
    )
    orders = relationship(
        "Order", back_populates="user",
        cascade="all, delete-orphan"
    )


class UserProfile(Base):
    __tablename__ = "user_profiles"

    id = mapped_column(Integer, primary_key=True)
    user_id = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"),
        unique=True, nullable=False
    )

    full_name = mapped_column(String(150), nullable=True)
    address = mapped_column(String(500), nullable=True)
    city = mapped_column(String(100), nullable=False)
    diet = mapped_column(String(30), nullable=False, default="veg")
    allergens = mapped_column(JSON, default=list, nullable=False)
    default_budget = mapped_column(Integer, default=500, nullable=False)

    user = relationship("User", back_populates="profile")
