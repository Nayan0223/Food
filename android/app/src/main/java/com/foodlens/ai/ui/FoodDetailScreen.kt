package com.foodlens.ai.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Favorite
import androidx.compose.material.icons.filled.FavoriteBorder
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.foodlens.ai.data.ApiClient
import com.foodlens.ai.data.FoodDetail
import com.foodlens.ai.data.Nutrition
import com.foodlens.ai.data.SessionStore
import kotlinx.coroutines.launch

@Composable
fun FoodDetailScreen(
    session: SessionStore,
    foodId: Int,
    onBack: () -> Unit
) {
    var detail by remember { mutableStateOf<FoodDetail?>(null) }
    var loading by remember { mutableStateOf(true) }
    var error by remember { mutableStateOf<String?>(null) }
    var isFavorite by remember { mutableStateOf(false) }
    var favoriteBusy by remember { mutableStateOf(false) }
    var favoriteMessage by remember { mutableStateOf<String?>(null) }
    val scope = rememberCoroutineScope()

    LaunchedEffect(foodId) {
        loading = true
        error = null
        try {
            detail = ApiClient.getFood(session.baseUrl, foodId)
        } catch (e: Exception) {
            error = e.message ?: "Could not load food details"
        }
        val token = session.token
        if (token != null) {
            try {
                isFavorite = ApiClient.favorites(session.baseUrl, token).any { it.id == foodId }
            } catch (e: Exception) {
                // Favorite state is optional.
            }
        }
        loading = false
    }

    fun toggleFavorite() {
        val token = session.token ?: return
        if (favoriteBusy) return
        favoriteBusy = true
        favoriteMessage = null
        scope.launch {
            try {
                if (isFavorite) {
                    ApiClient.removeFavorite(session.baseUrl, token, foodId)
                    isFavorite = false
                    favoriteMessage = "Removed from favorites"
                } else {
                    ApiClient.addFavorite(session.baseUrl, token, foodId)
                    isFavorite = true
                    favoriteMessage = "Saved to favorites"
                }
            } catch (e: Exception) {
                favoriteMessage = e.message ?: "Could not update favorites"
            } finally {
                favoriteBusy = false
            }
        }
    }

    ScreenColumn(
        title = detail?.name ?: "Food details",
        subtitle = detail?.category,
        onBack = onBack
    ) {
        val food = detail
        when {
            loading -> LoadingBox()
            food == null -> {
                ErrorText(error ?: "Food not found")
                EmptyState("This food is not available right now.")
            }
            else -> {
                Column(modifier = Modifier.fillMaxSize().verticalScroll(rememberScrollState())) {
                    Text(
                        text = food.description ?: "No description yet.",
                        style = MaterialTheme.typography.bodyMedium
                    )

                    if (food.aliases.isNotEmpty()) {
                        Spacer(Modifier.height(10.dp))
                        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                            for (alias in food.aliases.take(4)) {
                                Pill(
                                    text = "${alias.language.uppercase()}: ${alias.alias}",
                                    background = MaterialTheme.colorScheme.primaryContainer,
                                    foreground = MaterialTheme.colorScheme.onPrimaryContainer
                                )
                            }
                        }
                    }

                    Spacer(Modifier.height(8.dp))
                    OutlinedButton(onClick = { toggleFavorite() }, enabled = !favoriteBusy) {
                        Icon(
                            if (isFavorite) Icons.Default.Favorite else Icons.Default.FavoriteBorder,
                            contentDescription = null,
                            tint = if (isFavorite) DangerRed else MaterialTheme.colorScheme.primary
                        )
                        Spacer(Modifier.height(0.dp))
                        Text(
                            text = if (isFavorite) "  Remove from favorites" else "  Add to favorites"
                        )
                    }
                    favoriteMessage?.let {
                        Text(
                            it,
                            style = MaterialTheme.typography.labelSmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }

                    SectionTitle("Nutrition per 100 g (estimated)")
                    val nutrition = food.nutrition
                    if (nutrition == null) {
                        WarningBanner("No nutrition data is available for this food. The app does not invent values.")
                    } else {
                        InfoCard {
                            MacroRow(nutrition)
                            Spacer(Modifier.height(8.dp))
                            NutritionExtra(nutrition)
                        }
                        Spacer(Modifier.height(6.dp))
                        Text(
                            "Values are approximate for a typical recipe. Actual values change with ingredients, oil and portion size.",
                            style = MaterialTheme.typography.labelSmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }

                    SectionTitle("Likely ingredients")
                    if (food.ingredients.isEmpty()) {
                        Text("No ingredient data yet.", style = MaterialTheme.typography.bodyMedium)
                    } else {
                        InfoCard {
                            for (ing in food.ingredients) {
                                Row(
                                    modifier = Modifier.fillMaxWidth().padding(vertical = 3.dp),
                                    horizontalArrangement = Arrangement.SpaceBetween,
                                    verticalAlignment = Alignment.CenterVertically
                                ) {
                                    Text(ing.name, style = MaterialTheme.typography.bodyMedium)
                                    if (!ing.quantity.isNullOrBlank()) {
                                        Text(
                                            ing.quantity,
                                            style = MaterialTheme.typography.bodySmall,
                                            color = MaterialTheme.colorScheme.onSurfaceVariant
                                        )
                                    }
                                }
                            }
                        }
                    }

                    SectionTitle("Allergen information")
                    WarningBanner(
                        "A photo cannot prove a dish is allergen-free. Check the allergen list and confirm ingredients before eating."
                    )
                    Spacer(Modifier.height(6.dp))
                    InfoCard {
                        if (food.allergens.isEmpty()) {
                            Text(
                                "No common allergen is listed for the standard recipe. Other ingredients or cross-contact are still possible. Verify before eating.",
                                style = MaterialTheme.typography.bodySmall,
                                color = MaterialTheme.colorScheme.onSurfaceVariant
                            )
                        } else {
                            for (allergen in food.allergens) {
                                Text(
                                    allergen.allergenName,
                                    style = MaterialTheme.typography.titleSmall,
                                    fontWeight = FontWeight.Bold,
                                    color = DangerRed
                                )
                                Text(
                                    allergen.evidence,
                                    style = MaterialTheme.typography.bodySmall,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                                    modifier = Modifier.padding(bottom = 6.dp)
                                )
                            }
                        }
                    }

                    SectionTitle("Recipes")
                    if (food.recipes.isEmpty()) {
                        Text("No recipe yet.", style = MaterialTheme.typography.bodyMedium)
                    } else {
                        for (recipe in food.recipes) {
                            InfoCard(modifier = Modifier.padding(bottom = 8.dp)) {
                                Text(
                                    recipe.title ?: "Recipe",
                                    style = MaterialTheme.typography.titleSmall,
                                    fontWeight = FontWeight.Bold
                                )
                                recipe.cookingTime?.let {
                                    Text(
                                        "Cooking time: about $it minutes",
                                        style = MaterialTheme.typography.labelSmall,
                                        color = MaterialTheme.colorScheme.secondary,
                                        fontWeight = FontWeight.SemiBold
                                    )
                                }
                                Spacer(Modifier.height(6.dp))
                                Text(
                                    recipe.instructions,
                                    style = MaterialTheme.typography.bodyMedium
                                )
                            }
                        }
                    }

                    Spacer(Modifier.height(12.dp))
                    Text(
                        text = "FoodLens AI gives general food information only. It is not medical or allergy advice.",
                        style = MaterialTheme.typography.labelSmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                    Spacer(Modifier.height(16.dp))
                }
            }
        }
    }
}

@Composable
private fun NutritionExtra(nutrition: Nutrition) {
    KeyValueRow("Fibre", "${formatNumber(nutrition.fiber)} g")
    KeyValueRow("Sugar", "${formatNumber(nutrition.sugar)} g")
    KeyValueRow("Sodium", "${formatNumber(nutrition.sodium)} mg")
}
