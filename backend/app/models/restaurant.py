
from sqlalchemy import (
    Boolean, Float, Integer, String, Text
)
from sqlalchemy.orm import relationship, mapped_column

from app.database.db import Base


class Restaurant(Base):
    __tablename__ = "restaurants"

    id = mapped_column(String(10), primary_key=True)
    name = mapped_column(String(200), nullable=False, index=True)
    city = mapped_column(String(100), nullable=False, index=True)
    cuisine = mapped_column(String(100), nullable=False, index=True)
    description = mapped_column(Text, nullable=True)

    lat = mapped_column(Float, nullable=False)
    lng = mapped_column(Float, nullable=False)

    rating = mapped_column(Float, nullable=False)
    open_hours = mapped_column(String(50), nullable=False)
    is_open = mapped_column(Boolean, default=True, nullable=False)
    price_band = mapped_column(Integer, nullable=False)

    dishes = relationship(
        "Dish",
        back_populates="restaurant",
        cascade="all, delete-orphan"
    )
