
import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.db import Base
from app.models.restaurant import Restaurant


@pytest.fixture
def db_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )

    Base.metadata.create_all(bind=engine)

    session = TestingSessionLocal()

    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture
def sample_restaurant(db_session):
    restaurant = Restaurant(
        id="TEST001",
        name="Test Restaurant",
        city="Bengaluru",
        cuisine="South Indian",
        description="Restaurant created for ETA testing.",
        lat=13.0,
        lng=77.0,
        rating=4.5,
        open_hours="10:00-23:00",
        is_open=True,
        price_band=2,
    )

    db_session.add(restaurant)
    db_session.commit()
    db_session.refresh(restaurant)

    return restaurant
