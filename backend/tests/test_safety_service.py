
from types import SimpleNamespace

import pytest

from app.services.safety_service import (
    normalize_allergen,
    normalize_allergens,
    get_dietary_violations,
    check_dish_safety,
    get_safe_dishes,
)


def make_dish(
    dish_id="D_TEST",
    name="Test Dish",
    veg_type="veg",
    jain_friendly=True,
    allergens=None,
):
    return SimpleNamespace(
        id=dish_id,
        name=name,
        veg_type=veg_type,
        jain_friendly=jain_friendly,
        allergens=allergens or [],
    )


@pytest.mark.parametrize(
    "input_value,expected",
    [
        ("peanut", "peanut"),
        ("peanuts", "peanut"),
        ("groundnut", "peanut"),
        ("dairy", "milk"),
        ("milk", "milk"),
        ("tree_nut", "tree_nut"),
        ("tree nuts", "tree_nut"),
        ("wheat", "gluten"),
        ("soya", "soy"),
    ],
)
def test_allergen_normalization(input_value, expected):
    assert normalize_allergen(input_value) == expected


def test_normalize_allergens_removes_alias_duplicates():
    result = normalize_allergens(
        ["peanut", "peanuts", "groundnut"]
    )

    assert result == {"peanut"}


def test_vegetarian_user_rejects_egg_dish():
    violations = get_dietary_violations(
        user_diet="veg",
        dish_veg_type="egg",
        jain_friendly=False,
    )

    assert violations


def test_vegetarian_user_rejects_nonveg_dish():
    violations = get_dietary_violations(
        user_diet="veg",
        dish_veg_type="nonveg",
        jain_friendly=False,
    )

    assert violations


def test_eggetarian_user_accepts_egg_dish():
    violations = get_dietary_violations(
        user_diet="eggetarian",
        dish_veg_type="egg",
        jain_friendly=False,
    )

    assert violations == []


def test_eggetarian_user_rejects_nonveg_dish():
    violations = get_dietary_violations(
        user_diet="eggetarian",
        dish_veg_type="nonveg",
        jain_friendly=False,
    )

    assert violations


def test_jain_user_requires_jain_friendly_vegetarian_dish():
    dish = make_dish(
        veg_type="veg",
        jain_friendly=False,
    )

    result = check_dish_safety(
        dish=dish,
        user_diet="jain",
        user_allergens=[],
    )

    assert result["is_safe"] is False


def test_jain_user_accepts_jain_friendly_vegetarian_dish():
    dish = make_dish(
        veg_type="veg",
        jain_friendly=True,
    )

    result = check_dish_safety(
        dish=dish,
        user_diet="jain",
        user_allergens=[],
    )

    assert result["is_safe"] is True


def test_peanut_alias_is_detected():
    dish = make_dish(
        allergens=["peanut"],
    )

    result = check_dish_safety(
        dish=dish,
        user_diet="veg",
        user_allergens=["peanuts"],
    )

    assert result["is_safe"] is False
    assert "peanut" in result["allergen_conflicts"]


def test_safe_dishes_filters_incompatible_dishes():
    dishes = [
        make_dish(
            dish_id="D1",
            name="Plain Idli",
            allergens=[],
        ),
        make_dish(
            dish_id="D2",
            name="Peanut Rice",
            allergens=["peanut"],
        ),
        make_dish(
            dish_id="D3",
            name="Egg Rice",
            veg_type="egg",
        ),
    ]

    safe = get_safe_dishes(
        dishes=dishes,
        user_diet="veg",
        user_allergens=["peanuts"],
    )

    assert [dish.id for dish in safe] == ["D1"]


def test_unknown_diet_is_rejected():
    violations = get_dietary_violations(
        user_diet="unknown",
        dish_veg_type="veg",
        jain_friendly=True,
    )

    assert violations
