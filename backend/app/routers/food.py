import io
import uuid

from fastapi import APIRouter, Depends, File, HTTPException, Response, UploadFile, status
from PIL import Image, UnidentifiedImageError
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from ..config import settings
from ..database import get_db
from ..deps import get_current_user
from ..models import FoodAlias, FoodItem, Scan, ScanItem, User
from ..schemas import (
    ConfirmRequest,
    FoodDetail,
    FoodSummary,
    NutritionOut,
    RecipeOut,
    ScanOut,
)
from ..serializers import food_detail, food_summary, match_food, scan_out
from ..services.nutrition import apply_scan_item_nutrition
from ..services.recognizer import get_recognizer

router = APIRouter(prefix="/food", tags=["food"])

PIL_FORMATS = {"JPEG", "PNG", "WEBP"}


def _validate_image(content_type: str, data: bytes) -> None:
    if content_type not in settings.allowed_image_types:
        raise HTTPException(
            status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            "Use a JPEG, PNG or WEBP image",
        )
    if not data:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Image file is empty")
    if len(data) > settings.max_upload_bytes:
        raise HTTPException(status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, "Image is larger than 8 MB")
    try:
        with Image.open(io.BytesIO(data)) as img:
            fmt = img.format
            img.verify()
    except (UnidentifiedImageError, OSError):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "File is not a valid image")
    if fmt not in PIL_FORMATS:
        raise HTTPException(status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, "Use a JPEG, PNG or WEBP image")


def _get_food_or_404(db: Session, food_id: int) -> FoodItem:
    food = db.get(FoodItem, food_id)
    if food is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Food not found")
    return food


@router.get("/search", response_model=list[FoodSummary])
def search_foods(q: str = "", limit: int = 20, db: Session = Depends(get_db)):
    limit = max(1, min(limit, 50))
    query = db.query(FoodItem)
    term = q.strip()
    if term:
        like = f"%{term}%"
        alias_food_ids = select(FoodAlias.food_id).where(FoodAlias.alias.ilike(like))
        query = query.filter(
            or_(
                FoodItem.name.ilike(like),
                FoodItem.category.ilike(like),
                FoodItem.id.in_(alias_food_ids),
            )
        )
    foods = query.order_by(FoodItem.name).limit(limit).all()
    return [food_summary(f) for f in foods]


@router.get("/{food_id}", response_model=FoodDetail)
def get_food(food_id: int, db: Session = Depends(get_db)):
    return food_detail(_get_food_or_404(db, food_id))


@router.get("/{food_id}/nutrition", response_model=NutritionOut)
def get_food_nutrition(food_id: int, db: Session = Depends(get_db)):
    food = _get_food_or_404(db, food_id)
    fact = food.nutrition[0] if food.nutrition else None
    if fact is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No nutrition data for this food")
    return NutritionOut.model_validate(fact)


@router.get("/{food_id}/recipe", response_model=list[RecipeOut])
def get_food_recipes(food_id: int, db: Session = Depends(get_db)):
    food = _get_food_or_404(db, food_id)
    return [RecipeOut.model_validate(r) for r in food.recipes]


@router.post("/scan", response_model=ScanOut, status_code=status.HTTP_201_CREATED)
async def scan_food(
    image: UploadFile = File(...),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    data = await image.read(settings.max_upload_bytes + 1)
    _validate_image(image.content_type or "", data)

    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    ext = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}[image.content_type]
    filename = f"{uuid.uuid4().hex}.{ext}"
    (settings.upload_dir / filename).write_bytes(data)
    image_url = f"/uploads/{filename}"

    predictions = get_recognizer().recognize(data, image.filename or "")

    scan = Scan(
        user_id=user.id,
        image_url=image_url,
        status="completed",
        requires_user_confirmation=True,
    )
    db.add(scan)
    db.flush()

    for pred in predictions:
        food = match_food(db, pred.name)
        db.add(
            ScanItem(
                scan_id=scan.id,
                food_id=food.id if food else None,
                name=food.name if food else pred.name,
                confidence=round(float(pred.confidence), 2),
                portion_grams=None,
            )
        )

    db.commit()
    db.refresh(scan)
    return scan_out(scan)


@router.get("/scan/{scan_id}", response_model=ScanOut)
def get_scan(
    scan_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    scan = db.get(Scan, scan_id)
    if scan is None or scan.user_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Scan not found")
    return scan_out(scan)


@router.post("/confirm", response_model=ScanOut)
def confirm_scan(
    payload: ConfirmRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    scan = db.get(Scan, payload.scan_id)
    if scan is None or scan.user_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Scan not found")

    items_by_id = {item.id: item for item in scan.items}
    for update in payload.items:
        item = items_by_id.get(update.scan_item_id)
        if item is None:
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST,
                f"Item {update.scan_item_id} is not part of this scan",
            )
        if update.food_id is not None:
            food = _get_food_or_404(db, update.food_id)
            item.food = food
            item.food_id = food.id
            item.name = food.name
        elif update.name is not None and update.name.strip():
            item.name = update.name.strip()
        if update.portion_grams is not None:
            item.portion_grams = update.portion_grams
        apply_scan_item_nutrition(db, item)

    scan.requires_user_confirmation = False
    scan.status = "confirmed"
    db.commit()
    db.refresh(scan)
    return scan_out(scan)


@router.delete("/scan/{scan_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_scan(
    scan_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    scan = db.get(Scan, scan_id)
    if scan is None or scan.user_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Scan not found")
    db.delete(scan)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
