
import re
from typing import Any


# Canonical allergen names and common aliases.
ALLERGEN_ALIASES = {
    "peanut": "peanut",
    "peanuts": "peanut",
    "groundnut": "peanut",
    "groundnuts": "peanut",

    "milk": "milk",
    "dairy": "milk",
    "lactose": "milk",

    "tree nut": "tree_nut",
    "tree nuts": "tree_nut",
    "tree_nut": "tree_nut",
    "tree_nuts": "tree_nut",

    "gluten": "gluten",
    "wheat": "gluten",

    "soy": "soy",
    "soya": "soy",
    "soybean": "soy",
    "soybeans": "soy",

    "egg": "egg",
    "eggs": "egg",

    "shellfish": "shellfish",
    "prawn": "shellfish",
    "prawns": "shellfish",
    "shrimp": "shellfish",
    "crab": "shellfish",
    "crab meat": "shellfish",

    "fish": "fish",
}


def normalize_allergen(allergen: str) -> str:
    """Normalize an allergen name into its canonical representation."""

    normalized = re.sub(
        r"\s+",
        " ",
        allergen.strip().casefold().replace("-", " ").replace("_", " "),
    )

    # Preserve canonical underscore formatting for tree nuts.
    if normalized in {"tree nut", "tree nuts"}:
        return "tree_nut"

    return ALLERGEN_ALIASES.get(
        normalized,
        normalized.replace(" ", "_"),
    )


def normalize_allergens(allergens: list[str] | None) -> set[str]:
    """Normalize a collection of allergen names."""

    if not allergens:
        return set()

    return {
        normalize_allergen(allergen)
        for allergen in allergens
        if isinstance(allergen, str) and allergen.strip()
    }


def get_dietary_violations(
    user_diet: str,
    dish_veg_type: str,
    jain_friendly: bool,
) -> list[str]:
    """Return dietary restrictions violated by a dish."""

    diet = user_diet.strip().casefold()
    veg_type = dish_veg_type.strip().casefold()

    violations = []

    valid_diets = {"veg", "nonveg", "egg", "eggetarian", "jain"}
    valid_food_types = {"veg", "egg", "nonveg"}

    if diet not in valid_diets:
        return ["Unsupported dietary preference."]

    if veg_type not in valid_food_types:
        return ["Dish has an unknown dietary classification."]

    if diet == "veg" and veg_type != "veg":
        violations.append("Vegetarian preference violated.")

    elif diet in {"egg", "eggetarian"} and veg_type == "nonveg":
        violations.append("Eggetarian preference violated.")

    elif diet == "jain":
        if veg_type != "veg":
            violations.append("Jain diet requires vegetarian food.")

        if not jain_friendly:
            violations.append("Dish is not marked Jain-friendly.")

    return violations


def check_dish_safety(
    dish: Any,
    user_diet: str,
    user_allergens: list[str] | None,
) -> dict:
    """
    Check whether a dish satisfies a user's dietary and allergen
    restrictions.

    This checks declared dataset allergens. It does not verify
    ingredient completeness or cross-contamination.
    """

    dietary_violations = get_dietary_violations(
        user_diet=user_diet,
        dish_veg_type=dish.veg_type,
        jain_friendly=bool(dish.jain_friendly),
    )

    requested_allergens = normalize_allergens(user_allergens)
    dish_allergens = normalize_allergens(dish.allergens)

    allergen_conflicts = sorted(
        requested_allergens.intersection(dish_allergens)
    )

    violations = list(dietary_violations)

    if allergen_conflicts:
        violations.append(
            "Contains declared restricted allergens: "
            + ", ".join(allergen_conflicts)
        )

    is_safe = not violations

    return {
        "dish_id": dish.id,
        "dish_name": dish.name,
        "is_safe": is_safe,
        "dietary_violations": dietary_violations,
        "allergen_conflicts": allergen_conflicts,
        "violations": violations,
    }


def get_safe_dishes(
    dishes: list[Any],
    user_diet: str,
    user_allergens: list[str] | None,
) -> list[Any]:
    """Return only dishes compatible with declared user restrictions."""

    return [
        dish
        for dish in dishes
        if check_dish_safety(
            dish=dish,
            user_diet=user_diet,
            user_allergens=user_allergens,
        )["is_safe"]
    ]
