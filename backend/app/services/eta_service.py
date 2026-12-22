
import math
from typing import Optional

from sqlalchemy.orm import Session

from app.models.restaurant import Restaurant


# These are transparent planning assumptions, not live traffic data.
DEFAULT_AVERAGE_SPEED_KMH = 20.0
DEFAULT_ROAD_DISTANCE_FACTOR = 1.3


def _validate_coordinates(latitude: float, longitude: float) -> None:
    if not -90 <= latitude <= 90:
        raise ValueError("Latitude must be between -90 and 90.")

    if not -180 <= longitude <= 180:
        raise ValueError("Longitude must be between -180 and 180.")


def haversine_km(
    lat1: float,
    lng1: float,
    lat2: float,
    lng2: float,
) -> float:
    """Calculate straight-line distance between two coordinates in km."""
    _validate_coordinates(lat1, lng1)
    _validate_coordinates(lat2, lng2)

    earth_radius_km = 6371.0

    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lng = math.radians(lng2 - lng1)

    a = (
        math.sin(delta_lat / 2) ** 2
        + math.cos(lat1_rad)
        * math.cos(lat2_rad)
        * math.sin(delta_lng / 2) ** 2
    )

    # Protect against tiny floating-point errors.
    a = min(1.0, max(0.0, a))
    central_angle = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return earth_radius_km * central_angle


def get_city_reference_coordinates(
    db: Session,
    city: str,
) -> Optional[tuple[float, float]]:
    """
    Calculate the average coordinates of restaurants in a city.

    This is only a fallback reference point when customer coordinates
    have not been provided. It is not the customer's actual location.
    """
    locations = (
        db.query(Restaurant.lat, Restaurant.lng)
        .filter(
            Restaurant.city.ilike(city),
            Restaurant.lat.isnot(None),
            Restaurant.lng.isnot(None),
        )
        .all()
    )

    if not locations:
        return None

    average_lat = sum(float(row.lat) for row in locations) / len(locations)
    average_lng = sum(float(row.lng) for row in locations) / len(locations)

    return average_lat, average_lng


def estimate_delivery_eta(
    db: Session,
    restaurant: Restaurant,
    prep_minutes: int,
    delivery_lat: Optional[float] = None,
    delivery_lng: Optional[float] = None,
    average_speed_kmh: float = DEFAULT_AVERAGE_SPEED_KMH,
    road_distance_factor: float = DEFAULT_ROAD_DISTANCE_FACTOR,
) -> Optional[dict]:
    """
    Estimate delivery time as preparation time plus travel time.

    Exact customer coordinates are preferred. If they are unavailable,
    the city's average restaurant coordinates are used as an explicitly
    approximate reference point.
    """
    if prep_minutes < 0:
        raise ValueError("Preparation time cannot be negative.")

    if average_speed_kmh <= 0:
        raise ValueError("Average speed must be greater than zero.")

    if road_distance_factor < 1:
        raise ValueError("Road distance factor must be at least 1.")

    if (delivery_lat is None) != (delivery_lng is None):
        raise ValueError(
            "Provide both delivery_lat and delivery_lng, or neither."
        )

    if restaurant.lat is None or restaurant.lng is None:
        return None

    if delivery_lat is not None and delivery_lng is not None:
        _validate_coordinates(delivery_lat, delivery_lng)
        customer_lat = delivery_lat
        customer_lng = delivery_lng
        location_source = "customer_coordinates"
        is_approximate = False
    else:
        reference = get_city_reference_coordinates(db, restaurant.city)

        if reference is None:
            return None

        customer_lat, customer_lng = reference
        location_source = "city_average_reference"
        is_approximate = True

    straight_line_km = haversine_km(
        float(restaurant.lat),
        float(restaurant.lng),
        customer_lat,
        customer_lng,
    )

    estimated_road_km = straight_line_km * road_distance_factor

    travel_minutes = math.ceil(
        estimated_road_km / average_speed_kmh * 60
    )

    total_eta_minutes = int(prep_minutes) + travel_minutes

    return {
        "prep_minutes": int(prep_minutes),
        "straight_line_distance_km": round(straight_line_km, 2),
        "estimated_road_distance_km": round(estimated_road_km, 2),
        "estimated_travel_minutes": travel_minutes,
        "estimated_eta_minutes": total_eta_minutes,
        "location_source": location_source,
        "is_approximate": is_approximate,
        "assumed_average_speed_kmh": average_speed_kmh,
        "road_distance_factor": road_distance_factor,
    }
