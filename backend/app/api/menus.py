
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.models import Restaurant, Dish
from app.services.eta_service import (
    estimate_delivery_eta,
    get_city_reference_coordinates,
)


router = APIRouter(
    prefix="/api/restaurants",
    tags=["Menus"],
)


@router.get("/{restaurant_id}/menu")
def get_menu(
    restaurant_id: str,
    veg_type: str | None = Query(
        None,
        pattern="^(veg|egg|nonveg)$",
    ),
    jain_friendly: bool | None = None,
    max_price: float | None = Query(None, ge=0),
    max_spice_level: int | None = Query(None, ge=1, le=5),
    exclude_allergens: list[str] | None = Query(None),
    delivery_lat: float | None = Query(None, ge=-90, le=90),
    delivery_lng: float | None = Query(None, ge=-180, le=180),
    db: Session = Depends(get_db),
):
    if (delivery_lat is None) != (delivery_lng is None):
        raise HTTPException(
            status_code=422,
            detail="Provide both delivery_lat and delivery_lng, or neither.",
        )

    restaurant = db.query(Restaurant).filter(
        Restaurant.id == restaurant_id
    ).first()

    if restaurant is None:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found",
        )

    query = db.query(Dish).filter(
        Dish.restaurant_id == restaurant_id
    )

    if veg_type:
        query = query.filter(Dish.veg_type == veg_type)

    if jain_friendly is not None:
        query = query.filter(
            Dish.jain_friendly.is_(jain_friendly)
        )

    if max_price is not None:
        query = query.filter(Dish.price <= max_price)

    if max_spice_level is not None:
        query = query.filter(
            Dish.spice_level <= max_spice_level
        )

    dishes = query.order_by(Dish.rating.desc()).all()

    excluded = {
        allergen.strip().casefold()
        for allergen in (exclude_allergens or [])
        if allergen.strip()
    }

    city_reference = None

    if delivery_lat is None and delivery_lng is None:
        city_reference = get_city_reference_coordinates(
            db,
            restaurant.city,
        )

    items = []

    for dish in dishes:
        dish_allergens = {
            allergen.strip().casefold()
            for allergen in (dish.allergens or [])
            if allergen.strip()
        }

        if excluded.intersection(dish_allergens):
            continue

        eta = estimate_delivery_eta(
            db=db,
            restaurant=restaurant,
            prep_minutes=dish.prep_minutes,
            delivery_lat=delivery_lat,
            delivery_lng=delivery_lng,
            city_reference=city_reference,
        )

        items.append({
            "id": dish.id,
            "restaurant_id": dish.restaurant_id,
            "name": dish.name,
            "veg_type": dish.veg_type,
            "jain_friendly": dish.jain_friendly,
            "spice_level": dish.spice_level,
            "allergens": dish.allergens,
            "price": float(dish.price),
            "prep_minutes": dish.prep_minutes,
            "rating": dish.rating,
            "estimated_eta": eta,
        })

    return {
        "restaurant": {
            "id": restaurant.id,
            "name": restaurant.name,
            "is_open": restaurant.is_open,
        },
        "total": len(items),
        "items": items,
    }
