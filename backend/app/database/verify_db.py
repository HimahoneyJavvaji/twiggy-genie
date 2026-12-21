
from sqlalchemy import func
from app.database.db import SessionLocal
from app.models import Restaurant, Dish


def verify_database():
    db = SessionLocal()

    try:
        restaurant_count = (
            db.query(func.count(Restaurant.id)).scalar()
        )

        dish_count = (
            db.query(func.count(Dish.id)).scalar()
        )

        print("=" * 45)
        print("TWIGGY GENIE DATABASE VERIFICATION")
        print("=" * 45)

        print(f"Restaurants: {restaurant_count}")
        print(f"Dishes: {dish_count}")

        first_restaurant = db.get(Restaurant, "R001")
        first_dish = db.get(Dish, "D0001")

        print("\nSample restaurant:")

        if first_restaurant:
            print(first_restaurant.name)
            print(first_restaurant.city)

        print("\nSample dish:")

        if first_dish:
            print(first_dish.name)
            print(first_dish.restaurant_id)
            print(f"Price: Rs. {first_dish.price}")

        assert restaurant_count == 120
        assert dish_count == 3000
        assert first_restaurant is not None
        assert first_dish is not None

        print("\nDATABASE VERIFICATION PASSED")

    finally:
        db.close()


if __name__ == "__main__":
    verify_database()
