
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models import Restaurant, Dish
from app.services.eta_service import (
    estimate_delivery_eta,
    get_city_reference_coordinates,
)


def search_restaurants(
    db: Session,
    city: str | None = None,
    cuisine: str | None = None,
    min_rating: float | None = None,
    max_price_band: int | None = None,
    vegetarian_only: bool = False,
    available_only: bool = True,
    limit: int = 20,
    offset: int = 0,
    max_eta_minutes: int | None = None,
    delivery_lat: float | None = None,
    delivery_lng: float | None = None,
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
        query = query.filter(Restaurant.rating >= min_rating)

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

    # Calculate the fastest dish preparation time per restaurant.
    prep_rows = (
        db.query(
            Dish.restaurant_id,
            func.min(Dish.prep_minutes).label("min_prep_minutes"),
        )
        .group_by(Dish.restaurant_id)
        .all()
    )

    min_prep_by_restaurant = {
        row.restaurant_id: int(row.min_prep_minutes)
        for row in prep_rows
        if row.min_prep_minutes is not None
    }

    # Fetch candidates before pagination so ETA filtering is accurate.
    candidates = query.order_by(
        Restaurant.rating.desc(),
        Restaurant.name.asc(),
    ).all()

    
    eligible_items = []
    city_reference_cache = {}

    for restaurant in candidates:
        min_prep = min_prep_by_restaurant.get(restaurant.id)

        eta = None

        if min_prep is not None:
            city_reference = None

            if delivery_lat is None and delivery_lng is None:
                city_key = restaurant.city.strip().casefold()

                if city_key not in city_reference_cache:
                    city_reference_cache[city_key] = (
                        get_city_reference_coordinates(
                            db,
                            restaurant.city,
                        )
                    )

                city_reference = city_reference_cache[city_key]

            eta = estimate_delivery_eta(
                db=db,
                restaurant=restaurant,
                prep_minutes=min_prep,
                delivery_lat=delivery_lat,
                delivery_lng=delivery_lng,
                city_reference=city_reference,
            )

        eta_minutes = (
            eta["estimated_eta_minutes"]
            if eta is not None
            else None
        )

        if (
            max_eta_minutes is not None
            and (
                eta_minutes is None
                or eta_minutes > max_eta_minutes
            )
        ):
            continue

        item = {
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
            "longitude": restaurant.lng,
            "estimated_eta": eta,
            "eta_basis": "fastest_available_dish",
        }

        eligible_items.append(item)

    total = len(eligible_items)

    return {
        "total": total,
        "items": eligible_items[offset:offset + limit],
    }



def get_restaurant_by_id(
    db: Session,
    restaurant_id: str,
):
    return db.query(Restaurant).filter(
        Restaurant.id == restaurant_id
    ).first()
