from fastapi import APIRouter, Depends, HTTPException, Response, Query, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_admin_user
from ..models import (
    Allergen,
    FoodAlias,
    FoodAllergen,
    FoodIngredient,
    FoodItem,
    Ingredient,
    NutritionFact,
    Recipe,
    Scan,
    ScanItem,
    User,
    UserFavorite,
)
from ..schemas import (
    AdminStats,
    AliasOut,
    AllergenOut,
    FoodCreate,
    FoodDetail,
    FoodUpdate,
    IngredientOut,
    NutritionOut,
    RecipeOut,
)
from ..seed import get_or_create_allergen, get_or_create_ingredient
from ..serializers import food_detail

router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(get_admin_user)])


def _food_or_404(db: Session, food_id: int) -> FoodItem:
    food = db.get(FoodItem, food_id)
    if food is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Food not found")
    return food


@router.get("/foods", response_model=list[FoodDetail])
def list_foods_admin(db: Session = Depends(get_db)):
    return [food_detail(f) for f in db.query(FoodItem).order_by(FoodItem.name).all()]


@router.post("/foods", response_model=FoodDetail, status_code=status.HTTP_201_CREATED)
def create_food(payload: FoodCreate, db: Session = Depends(get_db)):
    name = payload.name.strip()
    if db.query(FoodItem).filter(func.lower(FoodItem.name) == name.lower()).first():
        raise HTTPException(status.HTTP_409_CONFLICT, "Food with this name already exists")
    food = FoodItem(name=name, category=payload.category, description=payload.description)
    db.add(food)
    db.flush()
    for a in payload.aliases:
        db.add(FoodAlias(food_id=food.id, language=a.language, alias=a.alias))
    for ing in payload.ingredients:
        ingredient = get_or_create_ingredient(db, ing.name.strip())
        db.add(FoodIngredient(food_id=food.id, ingredient_id=ingredient.id, quantity=ing.quantity))
    if payload.nutrition:
        db.add(NutritionFact(food_id=food.id, **payload.nutrition.model_dump()))
    for al in payload.allergens:
        allergen = get_or_create_allergen(db, al.allergen_name.strip())
        db.add(FoodAllergen(food_id=food.id, allergen_id=allergen.id, evidence=al.evidence))
    for r in payload.recipes:
        db.add(
            Recipe(
                food_id=food.id,
                title=r.title,
                instructions=r.instructions,
                cooking_time=r.cooking_time,
            )
        )
    db.commit()
    db.refresh(food)
    return food_detail(food)


@router.put("/foods/{food_id}", response_model=FoodDetail)
def update_food(food_id: int, payload: FoodUpdate, db: Session = Depends(get_db)):
    food = _food_or_404(db, food_id)
    if payload.name is not None:
        new_name = payload.name.strip()
        clash = (
            db.query(FoodItem)
            .filter(func.lower(FoodItem.name) == new_name.lower(), FoodItem.id != food_id)
            .first()
        )
        if clash:
            raise HTTPException(status.HTTP_409_CONFLICT, "Food with this name already exists")
        food.name = new_name
    if payload.category is not None:
        food.category = payload.category
    if payload.description is not None:
        food.description = payload.description
    db.commit()
    db.refresh(food)
    return food_detail(food)


@router.delete("/foods/{food_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_food(food_id: int, db: Session = Depends(get_db)):
    food = _food_or_404(db, food_id)
    db.query(ScanItem).filter(ScanItem.food_id == food.id).update({ScanItem.food_id: None})
    db.delete(food)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/foods/{food_id}/aliases", response_model=FoodDetail, status_code=status.HTTP_201_CREATED)
def add_alias(food_id: int, payload: AliasOut, db: Session = Depends(get_db)):
    food = _food_or_404(db, food_id)
    db.add(FoodAlias(food_id=food.id, language=payload.language, alias=payload.alias.strip()))
    db.commit()
    db.refresh(food)
    return food_detail(food)


@router.post("/foods/{food_id}/ingredients", response_model=FoodDetail, status_code=status.HTTP_201_CREATED)
def add_ingredient(food_id: int, payload: IngredientOut, db: Session = Depends(get_db)):
    food = _food_or_404(db, food_id)
    ingredient = get_or_create_ingredient(db, payload.name.strip())
    if payload.description and not ingredient.description:
        ingredient.description = payload.description
    db.add(FoodIngredient(food_id=food.id, ingredient_id=ingredient.id, quantity=payload.quantity))
    db.commit()
    db.refresh(food)
    return food_detail(food)


@router.post("/foods/{food_id}/allergens", response_model=FoodDetail, status_code=status.HTTP_201_CREATED)
def add_allergen(food_id: int, payload: AllergenOut, db: Session = Depends(get_db)):
    food = _food_or_404(db, food_id)
    allergen = get_or_create_allergen(db, payload.allergen_name.strip())
    db.add(FoodAllergen(food_id=food.id, allergen_id=allergen.id, evidence=payload.evidence))
    db.commit()
    db.refresh(food)
    return food_detail(food)


@router.put("/foods/{food_id}/nutrition", response_model=FoodDetail)
def set_nutrition(food_id: int, payload: NutritionOut, db: Session = Depends(get_db)):
    food = _food_or_404(db, food_id)
    values = payload.model_dump()
    if food.nutrition:
        fact = food.nutrition[0]
        for key, value in values.items():
            setattr(fact, key, value)
    else:
        db.add(NutritionFact(food_id=food.id, **values))
    db.commit()
    db.refresh(food)
    return food_detail(food)


@router.post("/foods/{food_id}/recipes", response_model=FoodDetail, status_code=status.HTTP_201_CREATED)
def add_recipe(food_id: int, payload: RecipeOut, db: Session = Depends(get_db)):
    food = _food_or_404(db, food_id)
    db.add(
        Recipe(
            food_id=food.id,
            title=payload.title,
            instructions=payload.instructions,
            cooking_time=payload.cooking_time,
        )
    )
    db.commit()
    db.refresh(food)
    return food_detail(food)


@router.get("/stats", response_model=AdminStats)
def stats(db: Session = Depends(get_db)):
    top = (
        db.query(ScanItem.name, func.count(ScanItem.id).label("count"))
        .group_by(ScanItem.name)
        .order_by(func.count(ScanItem.id).desc())
        .limit(10)
        .all()
    )
    return AdminStats(
        users=db.query(func.count(User.id)).scalar() or 0,
        foods=db.query(func.count(FoodItem.id)).scalar() or 0,
        scans=db.query(func.count(Scan.id)).scalar() or 0,
        favorites=db.query(func.count(UserFavorite.id)).scalar() or 0,
        top_scanned_foods=[{"name": name, "count": count} for name, count in top],
    )
