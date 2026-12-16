from datetime import datetime
from typing import List, Optional

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    is_admin: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    scans: Mapped[List["Scan"]] = relationship(back_populates="user", cascade="all, delete-orphan")


class FoodItem(Base):
    __tablename__ = "food_items"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(150), unique=True, index=True)
    category: Mapped[Optional[str]] = mapped_column(String(80))
    description: Mapped[Optional[str]] = mapped_column(Text)

    aliases: Mapped[List["FoodAlias"]] = relationship(
        back_populates="food", cascade="all, delete-orphan"
    )
    ingredients: Mapped[List["FoodIngredient"]] = relationship(
        back_populates="food", cascade="all, delete-orphan"
    )
    nutrition: Mapped[List["NutritionFact"]] = relationship(
        back_populates="food", cascade="all, delete-orphan"
    )
    allergens: Mapped[List["FoodAllergen"]] = relationship(
        back_populates="food", cascade="all, delete-orphan"
    )
    recipes: Mapped[List["Recipe"]] = relationship(
        back_populates="food", cascade="all, delete-orphan"
    )


class FoodAlias(Base):
    __tablename__ = "food_aliases"

    id: Mapped[int] = mapped_column(primary_key=True)
    food_id: Mapped[int] = mapped_column(ForeignKey("food_items.id", ondelete="CASCADE"), index=True)
    language: Mapped[str] = mapped_column(String(20), default="en")
    alias: Mapped[str] = mapped_column(String(150), index=True)

    food: Mapped[FoodItem] = relationship(back_populates="aliases")


class Ingredient(Base):
    __tablename__ = "ingredients"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(150), unique=True, index=True)
    description: Mapped[Optional[str]] = mapped_column(Text)


class FoodIngredient(Base):
    __tablename__ = "food_ingredients"

    id: Mapped[int] = mapped_column(primary_key=True)
    food_id: Mapped[int] = mapped_column(ForeignKey("food_items.id", ondelete="CASCADE"), index=True)
    ingredient_id: Mapped[int] = mapped_column(ForeignKey("ingredients.id", ondelete="CASCADE"))
    quantity: Mapped[Optional[str]] = mapped_column(String(120))

    food: Mapped[FoodItem] = relationship(back_populates="ingredients")
    ingredient: Mapped[Ingredient] = relationship()


class NutritionFact(Base):
    """Nutrient values per 100 g (or 100 ml for drinks)."""

    __tablename__ = "nutrition_facts"

    id: Mapped[int] = mapped_column(primary_key=True)
    food_id: Mapped[int] = mapped_column(ForeignKey("food_items.id", ondelete="CASCADE"), index=True)
    serving_size: Mapped[float] = mapped_column(Float, default=100.0)
    calories: Mapped[Optional[float]] = mapped_column(Float)
    protein: Mapped[Optional[float]] = mapped_column(Float)
    carbs: Mapped[Optional[float]] = mapped_column(Float)
    fat: Mapped[Optional[float]] = mapped_column(Float)
    fiber: Mapped[Optional[float]] = mapped_column(Float)
    sugar: Mapped[Optional[float]] = mapped_column(Float)
    sodium: Mapped[Optional[float]] = mapped_column(Float)

    food: Mapped[FoodItem] = relationship(back_populates="nutrition")


class Allergen(Base):
    __tablename__ = "allergens"

    id: Mapped[int] = mapped_column(primary_key=True)
    allergen_name: Mapped[str] = mapped_column(String(80), unique=True)


class FoodAllergen(Base):
    __tablename__ = "food_allergens"

    id: Mapped[int] = mapped_column(primary_key=True)
    food_id: Mapped[int] = mapped_column(ForeignKey("food_items.id", ondelete="CASCADE"), index=True)
    allergen_id: Mapped[int] = mapped_column(ForeignKey("allergens.id", ondelete="CASCADE"))
    evidence: Mapped[str] = mapped_column(String(255), default="Requires verification")

    food: Mapped[FoodItem] = relationship(back_populates="allergens")
    allergen: Mapped[Allergen] = relationship()


class Recipe(Base):
    __tablename__ = "recipes"

    id: Mapped[int] = mapped_column(primary_key=True)
    food_id: Mapped[int] = mapped_column(ForeignKey("food_items.id", ondelete="CASCADE"), index=True)
    title: Mapped[Optional[str]] = mapped_column(String(150))
    instructions: Mapped[str] = mapped_column(Text)
    cooking_time: Mapped[Optional[int]] = mapped_column(Integer)

    food: Mapped[FoodItem] = relationship(back_populates="recipes")


class Scan(Base):
    __tablename__ = "scans"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    image_url: Mapped[str] = mapped_column(String(500))
    status: Mapped[str] = mapped_column(String(30), default="completed")
    requires_user_confirmation: Mapped[bool] = mapped_column(Boolean, default=True)
    note: Mapped[Optional[str]] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    user: Mapped[User] = relationship(back_populates="scans")
    items: Mapped[List["ScanItem"]] = relationship(
        back_populates="scan", cascade="all, delete-orphan"
    )


class ScanItem(Base):
    __tablename__ = "scan_items"

    id: Mapped[int] = mapped_column(primary_key=True)
    scan_id: Mapped[int] = mapped_column(ForeignKey("scans.id", ondelete="CASCADE"), index=True)
    food_id: Mapped[Optional[int]] = mapped_column(ForeignKey("food_items.id", ondelete="SET NULL"))
    name: Mapped[str] = mapped_column(String(150))
    confidence: Mapped[Optional[float]] = mapped_column(Float)
    portion_grams: Mapped[Optional[float]] = mapped_column(Float)

    scan: Mapped[Scan] = relationship(back_populates="items")
    food: Mapped[Optional[FoodItem]] = relationship()
    nutrition: Mapped[Optional["ScanNutrition"]] = relationship(
        back_populates="scan_item", cascade="all, delete-orphan", uselist=False
    )


class ScanNutrition(Base):
    __tablename__ = "scan_nutrition"

    id: Mapped[int] = mapped_column(primary_key=True)
    scan_item_id: Mapped[int] = mapped_column(
        ForeignKey("scan_items.id", ondelete="CASCADE"), unique=True, index=True
    )
    calories: Mapped[Optional[float]] = mapped_column(Float)
    protein: Mapped[Optional[float]] = mapped_column(Float)
    carbs: Mapped[Optional[float]] = mapped_column(Float)
    fat: Mapped[Optional[float]] = mapped_column(Float)
    fiber: Mapped[Optional[float]] = mapped_column(Float)
    sugar: Mapped[Optional[float]] = mapped_column(Float)
    sodium: Mapped[Optional[float]] = mapped_column(Float)

    scan_item: Mapped[ScanItem] = relationship(back_populates="nutrition")


class UserFavorite(Base):
    __tablename__ = "user_favorites"
    __table_args__ = (UniqueConstraint("user_id", "food_id", name="uq_user_food_favorite"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    food_id: Mapped[int] = mapped_column(ForeignKey("food_items.id", ondelete="CASCADE"), index=True)
