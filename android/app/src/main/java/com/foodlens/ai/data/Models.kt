package com.foodlens.ai.data

data class User(
    val id: Int,
    val name: String,
    val email: String,
    val isAdmin: Boolean
)

data class AuthResponse(
    val accessToken: String,
    val user: User
)

data class FoodSummary(
    val id: Int,
    val name: String,
    val category: String?,
    val description: String?,
    val caloriesPer100g: Double?
)

data class FoodAlias(
    val language: String,
    val alias: String
)

data class FoodIngredient(
    val name: String,
    val quantity: String?,
    val description: String?
)

data class Nutrition(
    val servingSize: Double = 100.0,
    val calories: Double? = null,
    val protein: Double? = null,
    val carbs: Double? = null,
    val fat: Double? = null,
    val fiber: Double? = null,
    val sugar: Double? = null,
    val sodium: Double? = null
)

data class FoodAllergen(
    val allergenName: String,
    val evidence: String
)

data class Recipe(
    val title: String?,
    val instructions: String,
    val cookingTime: Int?
)

data class FoodDetail(
    val id: Int,
    val name: String,
    val category: String?,
    val description: String?,
    val aliases: List<FoodAlias>,
    val ingredients: List<FoodIngredient>,
    val nutrition: Nutrition?,
    val allergens: List<FoodAllergen>,
    val recipes: List<Recipe>
)

data class ScanItem(
    val id: Int,
    val foodId: Int?,
    val name: String,
    val matchedName: String?,
    val confidence: Double?,
    val portionGrams: Double?,
    val nutrition: Nutrition
)

data class ScanResult(
    val scanId: Int,
    val status: String,
    val imageUrl: String,
    val requiresUserConfirmation: Boolean,
    val foods: List<ScanItem>,
    val totals: Nutrition,
    val createdAt: String?,
    val note: String?
)

data class BarcodeProduct(
    val barcode: String,
    val name: String,
    val brand: String?,
    val quantity: String?,
    val ingredientsText: String?,
    val allergens: List<String>,
    val nutrition: Nutrition
)

class ApiException(message: String) : Exception(message)
