
from sqlalchemy import (
    Boolean, Float, ForeignKey, Integer, JSON,
    Numeric, String
)
from sqlalchemy.orm import relationship, mapped_column

from app.database.db import Base


class Dish(Base):
    __tablename__ = "dishes"

    id = mapped_column(String(10), primary_key=True)

    restaurant_id = mapped_column(
        String(10),
        ForeignKey("restaurants.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    name = mapped_column(String(200), nullable=False, index=True)

    veg_type = mapped_column(String(20), nullable=False, index=True)
    jain_friendly = mapped_column(Boolean, default=False, nullable=False)
    spice_level = mapped_column(Integer, nullable=False)

    allergens = mapped_column(JSON, default=list, nullable=False)

    price = mapped_column(Numeric(10, 2), nullable=False)
    prep_minutes = mapped_column(Integer, nullable=False)
    rating = mapped_column(Float, nullable=False)

    restaurant = relationship(
        "Restaurant",
        back_populates="dishes"
    )
