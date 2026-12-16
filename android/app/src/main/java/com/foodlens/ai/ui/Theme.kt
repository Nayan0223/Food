package com.foodlens.ai.ui

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

private val Green = Color(0xFF2E7D32)
private val GreenDark = Color(0xFF1B5E20)
private val GreenLight = Color(0xFFE8F5E9)
private val Orange = Color(0xFFEF6C00)
private val Cream = Color(0xFFFFF8F0)

val SuccessGreen = Color(0xFF2E7D32)
val WarningOrange = Color(0xFFEF6C00)
val DangerRed = Color(0xFFC62828)

private val FoodLensColors = lightColorScheme(
    primary = Green,
    onPrimary = Color.White,
    primaryContainer = GreenLight,
    onPrimaryContainer = GreenDark,
    secondary = Orange,
    onSecondary = Color.White,
    secondaryContainer = Color(0xFFFFE0B2),
    onSecondaryContainer = Color(0xFF4E2600),
    background = Cream,
    onBackground = Color(0xFF1C1B1F),
    surface = Color.White,
    onSurface = Color(0xFF1C1B1F),
    surfaceVariant = Color(0xFFF3EFE9),
    onSurfaceVariant = Color(0xFF49454F),
    error = DangerRed,
    outline = Color(0xFFB5B0A8)
)

@Composable
fun FoodLensTheme(content: @Composable () -> Unit) {
    MaterialTheme(colorScheme = FoodLensColors, content = content)
}
