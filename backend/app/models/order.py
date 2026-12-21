
from datetime import datetime, timezone

from sqlalchemy import (
    DateTime, ForeignKey, Integer, JSON,
    Numeric, String
)
from sqlalchemy.orm import relationship, mapped_column

from app.database.db import Base


def utc_now():
    return datetime.now(timezone.utc)


class Order(Base):
    __tablename__ = "orders"

    id = mapped_column(Integer, primary_key=True)

    user_id = mapped_column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    restaurant_id = mapped_column(
        String(10),
        ForeignKey("restaurants.id"),
        nullable=False
    )

    status = mapped_column(
        String(30), default="PLACED", nullable=False
    )

    total_amount = mapped_column(
        Numeric(10, 2), nullable=False
    )

    delivery_address = mapped_column(String(500), nullable=False)

    created_at = mapped_column(
        DateTime(timezone=True), default=utc_now
    )

    user = relationship("User", back_populates="orders")
    restaurant = relationship("Restaurant")

    items = relationship(
        "OrderItem",
        back_populates="order",
        cascade="all, delete-orphan"
    )

    events = relationship(
        "OrderEvent",
        back_populates="order",
        cascade="all, delete-orphan"
    )


class OrderItem(Base):
    __tablename__ = "order_items"

    id = mapped_column(Integer, primary_key=True)

    order_id = mapped_column(
        Integer,
        ForeignKey("orders.id", ondelete="CASCADE"),
        nullable=False
    )

    dish_id = mapped_column(
        String(10),
        ForeignKey("dishes.id"),
        nullable=False
    )

    dish_name = mapped_column(String(200), nullable=False)
    quantity = mapped_column(Integer, nullable=False)
    unit_price = mapped_column(Numeric(10, 2), nullable=False)

    order = relationship("Order", back_populates="items")


class OrderConfirmation(Base):
    __tablename__ = "order_confirmations"

    id = mapped_column(Integer, primary_key=True)

    confirmation_hash = mapped_column(
        String(64), unique=True, nullable=False, index=True
    )

    user_id = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )

    cart_snapshot_hash = mapped_column(String(64), nullable=False)

    expires_at = mapped_column(DateTime(timezone=True), nullable=False)
    used_at = mapped_column(DateTime(timezone=True), nullable=True)
    created_at = mapped_column(DateTime(timezone=True), default=utc_now)


class OrderEvent(Base):
    __tablename__ = "order_events"

    id = mapped_column(Integer, primary_key=True)

    order_id = mapped_column(
        Integer,
        ForeignKey("orders.id", ondelete="CASCADE"),
        nullable=False
    )

    status = mapped_column(String(30), nullable=False)
    message = mapped_column(String(500), nullable=True)

    created_at = mapped_column(
        DateTime(timezone=True), default=utc_now
    )

    order = relationship("Order", back_populates="events")
