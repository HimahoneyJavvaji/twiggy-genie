
from datetime import datetime, timezone

from sqlalchemy import (
    DateTime, ForeignKey, Integer, Numeric,
    String, UniqueConstraint
)
from sqlalchemy.orm import relationship, mapped_column

from app.database.db import Base


def utc_now():
    return datetime.now(timezone.utc)


class Cart(Base):
    __tablename__ = "carts"

    id = mapped_column(Integer, primary_key=True)

    user_id = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False
    )

    status = mapped_column(
        String(30), default="active", nullable=False
    )

    created_at = mapped_column(
        DateTime(timezone=True), default=utc_now
    )
    updated_at = mapped_column(
        DateTime(timezone=True), default=utc_now,
        onupdate=utc_now
    )

    user = relationship("User", back_populates="cart")

    items = relationship(
        "CartItem",
        back_populates="cart",
        cascade="all, delete-orphan"
    )


class CartItem(Base):
    __tablename__ = "cart_items"

    __table_args__ = (
        UniqueConstraint("cart_id", "dish_id", name="uq_cart_dish"),
    )

    id = mapped_column(Integer, primary_key=True)

    cart_id = mapped_column(
        Integer,
        ForeignKey("carts.id", ondelete="CASCADE"),
        nullable=False
    )

    dish_id = mapped_column(
        String(10),
        ForeignKey("dishes.id"),
        nullable=False
    )

    quantity = mapped_column(Integer, default=1, nullable=False)

    unit_price = mapped_column(Numeric(10, 2), nullable=False)

    cart = relationship("Cart", back_populates="items")
    dish = relationship("Dish")
