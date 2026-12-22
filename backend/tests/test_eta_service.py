
import pytest

from app.services.eta_service import (
    estimate_delivery_eta,
    haversine_km,
)


def test_same_coordinates_have_zero_distance():
    distance = haversine_km(13.0, 77.0, 13.0, 77.0)
    assert distance == 0


def test_haversine_returns_positive_distance():
    distance = haversine_km(13.0, 77.0, 13.1, 77.1)
    assert distance > 0


def test_eta_uses_exact_customer_coordinates(db_session, sample_restaurant):
    result = estimate_delivery_eta(
        db=db_session,
        restaurant=sample_restaurant,
        prep_minutes=10,
        delivery_lat=float(sample_restaurant.lat),
        delivery_lng=float(sample_restaurant.lng),
    )

    assert result is not None
    assert result["estimated_travel_minutes"] == 0
    assert result["estimated_eta_minutes"] == 10
    assert result["is_approximate"] is False


def test_eta_rejects_only_one_customer_coordinate(
    db_session,
    sample_restaurant,
):
    with pytest.raises(ValueError):
        estimate_delivery_eta(
            db=db_session,
            restaurant=sample_restaurant,
            prep_minutes=10,
            delivery_lat=13.0,
        )


def test_eta_rejects_invalid_latitude(db_session, sample_restaurant):
    with pytest.raises(ValueError):
        estimate_delivery_eta(
            db=db_session,
            restaurant=sample_restaurant,
            prep_minutes=10,
            delivery_lat=95.0,
            delivery_lng=77.0,
        )
