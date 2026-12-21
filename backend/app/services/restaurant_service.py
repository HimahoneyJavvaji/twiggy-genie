
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models import Restaurant, Dish


def search_restaurants(
    db: Session,
    city: str | None = None,
    cuisine: str | None = None,
    min_rating: float | None = None,
    max_price_band: int | None = None,
    vegetarian_only: bool = False,
    available_only: bool = True,
    limit: int = 20,
    offset: int = 0
):
    query = db.query(Restaurant)

    if city:
        query = query.filter(
            func.lower(Restaurant.city) == city.strip().lower()
        )

    if cuisine:
        query = query.filter(
            func.lower(Restaurant.cuisine).contains(
                cuisine.strip().lower()
            )
        )

    if min_rating is not None:
        query = query.filter(
            Restaurant.rating >= min_rating
        )

    if max_price_band is not None:
        query = query.filter(
            Restaurant.price_band <= max_price_band
        )

    if available_only:
        query = query.filter(Restaurant.is_open.is_(True))

    if vegetarian_only:
        query = query.filter(
            Restaurant.dishes.any(Dish.veg_type == "veg")
        )

    total = query.count()

    restaurants = (
        query.order_by(
            Restaurant.rating.desc(),
            Restaurant.name.asc()
        )
        .offset(offset)
        .limit(limit)
        .all()
    )

    return {
        "total": total,
        "items": [
            {
                "id": restaurant.id,
                "name": restaurant.name,
                "city": restaurant.city,
                "cuisine": restaurant.cuisine,
                "description": restaurant.description,
                "rating": restaurant.rating,
                "price_band": restaurant.price_band,
                "is_open": restaurant.is_open,
                "open_hours": restaurant.open_hours,
                "latitude": restaurant.lat,
                "longitude": restaurant.lng
            }
            for restaurant in restaurants
        ]
    }


def get_restaurant_by_id(
    db: Session,
    restaurant_id: str
):
    return db.query(Restaurant).filter(
        Restaurant.id == restaurant_id
    ).first()
