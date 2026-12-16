from typing import Optional

from sqlalchemy.orm import Session

from .models import FoodItem, Scan
from .schemas import (
    AllergenOut,
    AliasOut,
    FoodDetail,
    FoodSummary,
    IngredientOut,
    NutritionOut,
    RecipeOut,
    ScanItemOut,
    ScanNutritionOut,
    ScanOut,
)
from .services.nutrition import sum_nutrition


def food_summary(food: FoodItem) -> FoodSummary:
    fact = food.nutrition[0] if food.nutrition else None
    return FoodSummary(
        id=food.id,
        name=food.name,
        category=food.category,
        description=food.description,
        calories_per_100g=fact.calories if fact else None,
    )


def food_detail(food: FoodItem) -> FoodDetail:
    fact = food.nutrition[0] if food.nutrition else None
    return FoodDetail(
        id=food.id,
        name=food.name,
        category=food.category,
        description=food.description,
        aliases=[AliasOut.model_validate(a) for a in food.aliases],
        ingredients=[
            IngredientOut(
                name=fi.ingredient.name,
                quantity=fi.quantity,
                description=fi.ingredient.description,
            )
            for fi in food.ingredients
        ],
        nutrition=NutritionOut.model_validate(fact) if fact else None,
        allergens=[
            AllergenOut(allergen_name=fa.allergen.allergen_name, evidence=fa.evidence)
            for fa in food.allergens
        ],
        recipes=[RecipeOut.model_validate(r) for r in food.recipes],
    )


def scan_out(scan: Scan) -> ScanOut:
    items = []
    partials = []
    for item in scan.items:
        nutr = (
            ScanNutritionOut.model_validate(item.nutrition)
            if item.nutrition
            else ScanNutritionOut()
        )
        items.append(
            ScanItemOut(
                id=item.id,
                food_id=item.food_id,
                name=item.name,
                matched_name=item.food.name if item.food else None,
                confidence=item.confidence,
                portion_grams=item.portion_grams,
                nutrition=nutr,
            )
        )
        partials.append(nutr.model_dump())
    totals = sum_nutrition(partials) if partials else {}
    return ScanOut(
        scan_id=scan.id,
        status=scan.status,
        image_url=scan.image_url,
        requires_user_confirmation=scan.requires_user_confirmation,
        foods=items,
        totals=ScanNutritionOut(**totals) if totals else ScanNutritionOut(),
        created_at=scan.created_at,
        note=scan.note,
    )


def match_food(db: Session, predicted_name: str) -> Optional[FoodItem]:
    """Find a food by exact name or alias, then by partial name. Case-insensitive."""
    name = predicted_name.strip().lower()
    if not name:
        return None
    foods = db.query(FoodItem).all()
    for food in foods:
        if food.name.lower() == name:
            return food
    for food in foods:
        for alias in food.aliases:
            if alias.alias.lower() == name:
                return food
    # Partial match, longest food name first so "Masala Dosa" wins over "Dosa".
    for food in sorted(foods, key=lambda f: len(f.name), reverse=True):
        fname = food.name.lower()
        if fname in name or name in fname:
            return food
    return None
