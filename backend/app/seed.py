"""Seed the database with curated foods and an admin user.

Run: python -m app.seed
"""

from sqlalchemy.orm import Session

from .config import settings
from .database import Base, SessionLocal, engine
from .models import (
    Allergen,
    FoodAlias,
    FoodAllergen,
    FoodIngredient,
    FoodItem,
    Ingredient,
    NutritionFact,
    Recipe,
    User,
)
from .security import hash_password
from .seed_data import FOODS


def get_or_create_ingredient(db: Session, name: str) -> Ingredient:
    item = db.query(Ingredient).filter(Ingredient.name == name).first()
    if item is None:
        item = Ingredient(name=name)
        db.add(item)
        db.flush()
    return item


def get_or_create_allergen(db: Session, name: str) -> Allergen:
    item = db.query(Allergen).filter(Allergen.allergen_name == name).first()
    if item is None:
        item = Allergen(allergen_name=name)
        db.add(item)
        db.flush()
    return item


def seed_foods(db: Session) -> int:
    created = 0
    for data in FOODS:
        if db.query(FoodItem).filter(FoodItem.name == data["name"]).first():
            continue
        food = FoodItem(
            name=data["name"],
            category=data.get("category"),
            description=data.get("description"),
        )
        db.add(food)
        db.flush()

        for language, alias in data.get("aliases", []):
            db.add(FoodAlias(food_id=food.id, language=language, alias=alias))

        for ing_name, qty in data.get("ingredients", []):
            ingredient = get_or_create_ingredient(db, ing_name)
            db.add(FoodIngredient(food_id=food.id, ingredient_id=ingredient.id, quantity=qty))

        n = data.get("nutrition")
        if n:
            db.add(
                NutritionFact(
                    food_id=food.id,
                    serving_size=100.0,
                    calories=n.get("calories"),
                    protein=n.get("protein"),
                    carbs=n.get("carbs"),
                    fat=n.get("fat"),
                    fiber=n.get("fiber"),
                    sugar=n.get("sugar"),
                    sodium=n.get("sodium"),
                )
            )

        for allergen_name, evidence in data.get("allergens", []):
            allergen = get_or_create_allergen(db, allergen_name)
            db.add(FoodAllergen(food_id=food.id, allergen_id=allergen.id, evidence=evidence))

        recipe = data.get("recipe")
        if recipe:
            db.add(
                Recipe(
                    food_id=food.id,
                    title=recipe.get("title"),
                    instructions=recipe["instructions"],
                    cooking_time=recipe.get("cooking_time"),
                )
            )
        created += 1
    db.commit()
    return created


def seed_admin(db: Session) -> bool:
    if db.query(User).filter(User.email == settings.admin_email).first():
        return False
    db.add(
        User(
            name="Admin",
            email=settings.admin_email,
            password_hash=hash_password(settings.admin_password),
            is_admin=True,
        )
    )
    db.commit()
    return True


def init_db() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        count = seed_foods(db)
        admin = seed_admin(db)
        print(f"Seeded {count} foods. Admin created: {admin}")
    finally:
        db.close()


if __name__ == "__main__":
    init_db()
