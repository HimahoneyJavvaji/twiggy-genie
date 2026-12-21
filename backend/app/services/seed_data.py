
import json
from decimal import Decimal
from pathlib import Path

from sqlalchemy.orm import Session

from app.database.db import SessionLocal
from app.models import Restaurant, Dish


# Locate the project's data directory automatically.
PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = PROJECT_ROOT / "data"


def load_json(filename: str):
    file_path = DATA_DIR / filename

    if not file_path.exists():
        raise FileNotFoundError(
            f"Dataset file not found: {file_path}"
        )

    with file_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def validate_dataset(restaurants, dishes):
    if len(restaurants) != 120:
        raise ValueError(
            f"Expected 120 restaurants, found {len(restaurants)}"
        )

    if len(dishes) != 3000:
        raise ValueError(
            f"Expected 3000 dishes, found {len(dishes)}"
        )

    restaurant_ids = {item["id"] for item in restaurants}

    if len(restaurant_ids) != 120:
        raise ValueError("Duplicate restaurant IDs found.")

    dish_ids = [item["id"] for item in dishes]

    if len(set(dish_ids)) != 3000:
        raise ValueError("Duplicate dish IDs found.")

    for dish in dishes:
        if dish["restaurant_id"] not in restaurant_ids:
            raise ValueError(
                f"Unknown restaurant reference in dish {dish['id']}"
            )

        if not isinstance(dish["allergens"], list):
            raise ValueError(
                f"Invalid allergens field in dish {dish['id']}"
            )

    print("Dataset validation successful.")


def seed_restaurants(db: Session, restaurants):
    inserted = 0
    updated = 0

    for item in restaurants:
        restaurant = db.get(Restaurant, item["id"])

        if restaurant is None:
            restaurant = Restaurant(id=item["id"])
            db.add(restaurant)
            inserted += 1
        else:
            updated += 1

        restaurant.name = item["name"]
        restaurant.city = item["city"]
        restaurant.cuisine = item["cuisine"]
        restaurant.description = item.get("description")
        restaurant.lat = item["lat"]
        restaurant.lng = item["lng"]
        restaurant.rating = item["rating"]
        restaurant.open_hours = item["open_hours"]
        restaurant.is_open = item["is_open"]
        restaurant.price_band = item["price_band"]

    db.flush()

    print(
        f"Restaurants: {inserted} inserted, "
        f"{updated} updated"
    )


def seed_dishes(db: Session, dishes):
    inserted = 0
    updated = 0

    for item in dishes:
        dish = db.get(Dish, item["id"])

        if dish is None:
            dish = Dish(id=item["id"])
            db.add(dish)
            inserted += 1
        else:
            updated += 1

        dish.restaurant_id = item["restaurant_id"]
        dish.name = item["name"]
        dish.veg_type = item["veg_type"]
        dish.jain_friendly = item["jain_friendly"]
        dish.spice_level = item["spice_level"]
        dish.allergens = item["allergens"]
        dish.price = Decimal(str(item["price"]))
        dish.prep_minutes = item["prep_minutes"]
        dish.rating = item["rating"]

    db.flush()

    print(
        f"Dishes: {inserted} inserted, "
        f"{updated} updated"
    )


def seed_database():
    print("=" * 55)
    print("TWIGGY GENIE - DATASET IMPORT")
    print("=" * 55)

    restaurants = load_json("restaurants.json")
    dishes = load_json("dishes.json")

    validate_dataset(restaurants, dishes)

    db = SessionLocal()

    try:
        with db.begin():
            seed_restaurants(db, restaurants)
            seed_dishes(db, dishes)

        print("\nDataset imported successfully.")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
