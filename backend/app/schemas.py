from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# ---------- Auth ----------
class RegisterRequest(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    is_admin: bool


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# ---------- Food ----------
class AliasOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    language: str
    alias: str


class IngredientOut(BaseModel):
    name: str
    quantity: Optional[str] = None
    description: Optional[str] = None


class NutritionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    serving_size: float
    calories: Optional[float] = None
    protein: Optional[float] = None
    carbs: Optional[float] = None
    fat: Optional[float] = None
    fiber: Optional[float] = None
    sugar: Optional[float] = None
    sodium: Optional[float] = None


class AllergenOut(BaseModel):
    allergen_name: str
    evidence: str


class RecipeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    title: Optional[str] = None
    instructions: str
    cooking_time: Optional[int] = None


class FoodSummary(BaseModel):
    id: int
    name: str
    category: Optional[str] = None
    description: Optional[str] = None
    calories_per_100g: Optional[float] = None


class FoodDetail(BaseModel):
    id: int
    name: str
    category: Optional[str] = None
    description: Optional[str] = None
    aliases: List[AliasOut] = []
    ingredients: List[IngredientOut] = []
    nutrition: Optional[NutritionOut] = None
    allergens: List[AllergenOut] = []
    recipes: List[RecipeOut] = []


# ---------- Scan ----------
class ScanNutritionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    calories: Optional[float] = None
    protein: Optional[float] = None
    carbs: Optional[float] = None
    fat: Optional[float] = None
    fiber: Optional[float] = None
    sugar: Optional[float] = None
    sodium: Optional[float] = None


class ScanItemOut(BaseModel):
    id: int
    food_id: Optional[int] = None
    name: str
    matched_name: Optional[str] = None
    confidence: Optional[float] = None
    portion_grams: Optional[float] = None
    nutrition: ScanNutritionOut = ScanNutritionOut()


class ScanOut(BaseModel):
    scan_id: int
    status: str
    image_url: str
    requires_user_confirmation: bool
    foods: List[ScanItemOut]
    totals: ScanNutritionOut = ScanNutritionOut()
    created_at: Optional[datetime] = None
    note: Optional[str] = None


class ConfirmItem(BaseModel):
    scan_item_id: int
    food_id: Optional[int] = None
    name: Optional[str] = None
    portion_grams: Optional[float] = Field(default=None, gt=0, le=10000)


class ConfirmRequest(BaseModel):
    scan_id: int
    items: List[ConfirmItem]


class NoteUpdate(BaseModel):
    note: Optional[str] = Field(default=None, max_length=1000)


# ---------- Favorites / Barcode ----------
class FavoriteRequest(BaseModel):
    food_id: int


class BarcodeRequest(BaseModel):
    barcode: str = Field(min_length=8, max_length=14, pattern=r"^[0-9]+$")


# ---------- Admin ----------
class FoodCreate(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    category: Optional[str] = None
    description: Optional[str] = None
    aliases: List[AliasOut] = []
    ingredients: List[IngredientOut] = []
    nutrition: Optional[NutritionOut] = None
    allergens: List[AllergenOut] = []
    recipes: List[RecipeOut] = []


class FoodUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    description: Optional[str] = None


class AdminStats(BaseModel):
    users: int
    foods: int
    scans: int
    favorites: int
    top_scanned_foods: List[dict]
