from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user
from ..models import FoodItem, User, UserFavorite
from ..schemas import FavoriteRequest, FoodSummary
from ..serializers import food_summary

router = APIRouter(prefix="/favorites", tags=["favorites"])


@router.get("", response_model=list[FoodSummary])
def list_favorites(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = (
        db.query(FoodItem)
        .join(UserFavorite, UserFavorite.food_id == FoodItem.id)
        .filter(UserFavorite.user_id == user.id)
        .order_by(FoodItem.name)
        .all()
    )
    return [food_summary(f) for f in rows]


@router.post("", status_code=status.HTTP_201_CREATED)
def add_favorite(
    payload: FavoriteRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    food = db.get(FoodItem, payload.food_id)
    if food is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Food not found")
    existing = (
        db.query(UserFavorite)
        .filter(UserFavorite.user_id == user.id, UserFavorite.food_id == food.id)
        .first()
    )
    if existing is None:
        db.add(UserFavorite(user_id=user.id, food_id=food.id))
        db.commit()
    return {"message": "Saved to favorites", "food_id": food.id}


@router.delete("/{food_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_favorite(
    food_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = (
        db.query(UserFavorite)
        .filter(UserFavorite.user_id == user.id, UserFavorite.food_id == food_id)
        .first()
    )
    if row is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Favorite not found")
    db.delete(row)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
