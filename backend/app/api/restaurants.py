
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.services.restaurant_service import (
    search_restaurants,
    get_restaurant_by_id,
)


router = APIRouter(
    prefix="/api/restaurants",
    tags=["Restaurants"],
)


@router.get("")
def restaurant_search(
    city: str | None = None,
    cuisine: str | None = None,
    min_rating: float | None = Query(None, ge=0, le=5),
    max_price_band: int | None = Query(None, ge=1, le=4),
    vegetarian_only: bool = False,
    available_only: bool = True,
    max_eta_minutes: int | None = Query(None, ge=1),
    delivery_lat: float | None = Query(None, ge=-90, le=90),
    delivery_lng: float | None = Query(None, ge=-180, le=180),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    if (delivery_lat is None) != (delivery_lng is None):
        raise HTTPException(
            status_code=422,
            detail="Provide both delivery_lat and delivery_lng, or neither.",
        )

    return search_restaurants(
        db=db,
        city=city,
        cuisine=cuisine,
        min_rating=min_rating,
        max_price_band=max_price_band,
        vegetarian_only=vegetarian_only,
        available_only=available_only,
        limit=limit,
        offset=offset,
        max_eta_minutes=max_eta_minutes,
        delivery_lat=delivery_lat,
        delivery_lng=delivery_lng,
    )


@router.get("/{restaurant_id}")
def restaurant_details(
    restaurant_id: str,
    db: Session = Depends(get_db),
):
    restaurant = get_restaurant_by_id(db, restaurant_id)

    if restaurant is None:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found",
        )

    return {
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
    }
