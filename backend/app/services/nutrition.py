"""Nutrition helpers: scale per-100 g values to a portion and sum a meal."""

from typing import Dict, List, Optional

from sqlalchemy.orm import Session

from ..models import FoodItem, NutritionFact, ScanItem, ScanNutrition

NUTRIENTS = ("calories", "protein", "carbs", "fat", "fiber", "sugar", "sodium")


def nutrition_per_100g(food: FoodItem) -> Optional[NutritionFact]:
    if not food.nutrition:
        return None
    return food.nutrition[0]


def scale_nutrition(fact: Optional[NutritionFact], portion_grams: Optional[float]) -> Dict[str, Optional[float]]:
    empty = {key: None for key in NUTRIENTS}
    if fact is None or portion_grams is None:
        return empty
    factor = portion_grams / (fact.serving_size or 100.0)
    result: Dict[str, Optional[float]] = {}
    for key in NUTRIENTS:
        value = getattr(fact, key)
        result[key] = None if value is None else round(value * factor, 1)
    return result


def apply_scan_item_nutrition(db: Session, item: ScanItem) -> Dict[str, Optional[float]]:
    """Calculate and save nutrition for one scan item. Clears old values if data is missing."""
    values: Dict[str, Optional[float]] = {key: None for key in NUTRIENTS}
    if item.food is not None and item.portion_grams is not None:
        values = scale_nutrition(nutrition_per_100g(item.food), item.portion_grams)
    if item.nutrition is None:
        item.nutrition = ScanNutrition()
    for key in NUTRIENTS:
        setattr(item.nutrition, key, values[key])
    return values


def sum_nutrition(items: List[Dict[str, Optional[float]]]) -> Dict[str, Optional[float]]:
    totals: Dict[str, Optional[float]] = {}
    for key in NUTRIENTS:
        known = [item[key] for item in items if item.get(key) is not None]
        totals[key] = round(sum(known), 1) if known else None
    return totals
