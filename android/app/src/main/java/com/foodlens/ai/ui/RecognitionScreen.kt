package com.foodlens.ai.ui

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.Button
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.compose.ui.window.Dialog
import com.foodlens.ai.data.ApiClient
import com.foodlens.ai.data.ConfirmUpdate
import com.foodlens.ai.data.FoodSummary
import com.foodlens.ai.data.ScanItem
import com.foodlens.ai.data.ScanResult
import com.foodlens.ai.data.SessionStore
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch

@Composable
fun RecognitionScreen(
    session: SessionStore,
    initialScan: ScanResult,
    onBack: () -> Unit,
    onOpenFood: (Int, String) -> Unit
) {
    var scan by remember { mutableStateOf(initialScan) }
    var portions by remember {
        mutableStateOf(initialScan.foods.associate { it.id to (it.portionGrams?.let { formatNumber(it) } ?: "") })
    }
    var overrides by remember { mutableStateOf<Map<Int, FoodSummary>>(emptyMap()) }
    var pickerFor by remember { mutableStateOf<ScanItem?>(null) }
    var submitting by remember { mutableStateOf(false) }
    var error by remember { mutableStateOf<String?>(null) }
    val scope = rememberCoroutineScope()

    fun confirm() {
        error = null
        val updates = mutableListOf<ConfirmUpdate>()
        for (item in scan.foods) {
            val gramsText = portions[item.id]?.trim().orEmpty()
            val grams = gramsText.toDoubleOrNull()
            if (gramsText.isNotEmpty() && (grams == null || grams <= 0)) {
                error = "Portion for ${item.name} must be a number above 0"
                return
            }
            val override = overrides[item.id]
            if (grams != null || override != null) {
                updates.add(ConfirmUpdate(item.id, grams, override?.id))
            }
        }
        if (updates.isEmpty()) {
            error = "Enter a portion in grams for at least one dish"
            return
        }
        submitting = true
        scope.launch {
            try {
                val token = session.token ?: throw IllegalStateException("Please sign in again")
                val updated = ApiClient.confirm(session.baseUrl, token, scan.scanId, updates)
                scan = updated
                overrides = emptyMap()
                portions = updated.foods.associate { it.id to (it.portionGrams?.let { formatNumber(it) } ?: "") }
            } catch (e: Exception) {
                error = e.message ?: "Could not calculate nutrition"
            } finally {
                submitting = false
            }
        }
    }

    ScreenColumn(
        title = "Scan results",
        subtitle = "Check each dish and add a portion",
        onBack = onBack
    ) {
        LazyColumn(
            modifier = Modifier.fillMaxSize(),
            verticalArrangement = Arrangement.spacedBy(0.dp)
        ) {
            item {
                RemoteImage(
                    url = fullImageUrl(session.baseUrl, scan.imageUrl),
                    modifier = Modifier.fillMaxWidth().height(170.dp).clip(RoundedCornerShape(16.dp))
                )
                Spacer(Modifier.height(10.dp))
                WarningBanner(
                    "A photo cannot show exact ingredients, oil, weight or allergens. " +
                        "Values below are estimates. Correct a dish or portion if it looks wrong."
                )
                Spacer(Modifier.height(4.dp))
            }

            item {
                SectionTitle("Detected dishes (${scan.foods.size})")
                if (scan.foods.isEmpty()) {
                    EmptyState("No dishes found. Try another photo or search the food by name.")
                }
            }

            items(scan.foods, key = { it.id }) { item ->
                val override = overrides[item.id]
                val shownName = override?.name ?: item.name
                val shownFoodId = override?.id ?: item.foodId
                InfoCard(modifier = Modifier.padding(bottom = 10.dp)) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Column(modifier = Modifier.weight(1f)) {
                            Text(
                                text = shownName,
                                style = MaterialTheme.typography.titleMedium,
                                fontWeight = FontWeight.Bold,
                                color = if (shownFoodId != null) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurface,
                                modifier = if (shownFoodId != null) {
                                    Modifier.clickable { onOpenFood(shownFoodId, shownName) }
                                } else Modifier
                            )
                            if (override != null) {
                                Text(
                                    text = "Changed by you",
                                    style = MaterialTheme.typography.labelSmall,
                                    color = SuccessGreen
                                )
                            } else if (item.foodId == null) {
                                Text(
                                    text = "Not matched in food database",
                                    style = MaterialTheme.typography.labelSmall,
                                    color = DangerRed
                                )
                            }
                        }
                        val confidence = item.confidence
                        val pillColor = when {
                            confidence == null -> Color(0xFF757575)
                            confidence >= 0.8 -> SuccessGreen
                            confidence >= 0.5 -> WarningOrange
                            else -> DangerRed
                        }
                        Pill("Confidence ${formatConfidence(confidence)}", pillColor)
                    }

                    Spacer(Modifier.height(8.dp))
                    OutlinedTextField(
                        value = portions[item.id].orEmpty(),
                        onValueChange = { value ->
                            portions = portions + (item.id to value.filter { it.isDigit() || it == '.' })
                        },
                        label = { Text("Portion in grams (for example 150)") },
                        singleLine = true,
                        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Decimal),
                        modifier = Modifier.fillMaxWidth()
                    )

                    Spacer(Modifier.height(4.dp))
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        TextButton(onClick = { pickerFor = item }) { Text("Change dish") }
                        if (shownFoodId != null) {
                            TextButton(onClick = { onOpenFood(shownFoodId, shownName) }) { Text("View details") }
                        }
                    }

                    val n = item.nutrition
                    if (n.calories != null || n.protein != null || n.carbs != null || n.fat != null) {
                        Text(
                            text = "Estimated for this portion",
                            style = MaterialTheme.typography.labelMedium,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                        Spacer(Modifier.height(6.dp))
                        MacroRow(n)
                        Spacer(Modifier.height(6.dp))
                        KeyValueRow("Fibre", "${formatNumber(n.fiber)} g")
                        KeyValueRow("Sugar", "${formatNumber(n.sugar)} g")
                        KeyValueRow("Sodium", "${formatNumber(n.sodium)} mg")
                    } else {
                        Text(
                            text = "Enter a portion, then tap Calculate nutrition.",
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }
                }
            }

            item {
                val t = scan.totals
                val hasTotals = t.calories != null || t.protein != null || t.carbs != null || t.fat != null
                if (hasTotals) {
                    InfoCard(modifier = Modifier.padding(bottom = 10.dp)) {
                        Text(
                            "Meal total (estimated)",
                            style = MaterialTheme.typography.titleSmall,
                            fontWeight = FontWeight.Bold
                        )
                        Spacer(Modifier.height(8.dp))
                        MacroRow(t)
                        Spacer(Modifier.height(6.dp))
                        Text(
                            "Only dishes with a portion are counted. Estimates are not medical advice.",
                            style = MaterialTheme.typography.labelSmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }
                }

                ErrorText(error)
                Spacer(Modifier.height(4.dp))
                Button(
                    onClick = { confirm() },
                    enabled = !submitting && scan.foods.isNotEmpty(),
                    modifier = Modifier.fillMaxWidth().height(50.dp)
                ) {
                    if (submitting) {
                        CircularProgressIndicator(
                            color = MaterialTheme.colorScheme.onPrimary,
                            strokeWidth = 2.dp,
                            modifier = Modifier.height(20.dp)
                        )
                    } else {
                        Text("Calculate nutrition")
                    }
                }
                Spacer(Modifier.height(16.dp))
            }
        }
    }

    val picking = pickerFor
    if (picking != null) {
        FoodPickerDialog(
            session = session,
            onDismiss = { pickerFor = null },
            onPick = { food ->
                overrides = overrides + (picking.id to food)
                pickerFor = null
            }
        )
    }
}

@Composable
private fun FoodPickerDialog(
    session: SessionStore,
    onDismiss: () -> Unit,
    onPick: (FoodSummary) -> Unit
) {
    var query by remember { mutableStateOf("") }
    var results by remember { mutableStateOf<List<FoodSummary>>(emptyList()) }
    var loading by remember { mutableStateOf(false) }
    var error by remember { mutableStateOf<String?>(null) }

    LaunchedEffect(query) {
        delay(250)
        loading = true
        error = null
        try {
            results = ApiClient.search(session.baseUrl, query).take(12)
        } catch (e: Exception) {
            error = e.message ?: "Search failed"
        }
        loading = false
    }

    Dialog(onDismissRequest = onDismiss) {
        Surface(shape = RoundedCornerShape(18.dp), color = MaterialTheme.colorScheme.surface) {
            Column(modifier = Modifier.padding(16.dp)) {
                Text(
                    "Choose the correct dish",
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.Bold
                )
                Spacer(Modifier.height(8.dp))
                OutlinedTextField(
                    value = query,
                    onValueChange = { query = it },
                    label = { Text("Search dish name") },
                    singleLine = true,
                    modifier = Modifier.fillMaxWidth()
                )
                ErrorText(error)
                if (loading) {
                    LoadingBox()
                }
                LazyColumn(modifier = Modifier.heightIn(max = 300.dp)) {
                    items(results, key = { it.id }) { food ->
                        Column(
                            modifier = Modifier
                                .fillMaxWidth()
                                .clickable { onPick(food) }
                                .padding(vertical = 10.dp)
                        ) {
                            Text(food.name, fontWeight = FontWeight.SemiBold)
                            Text(
                                food.category ?: "Food",
                                style = MaterialTheme.typography.labelSmall,
                                color = MaterialTheme.colorScheme.onSurfaceVariant
                            )
                        }
                    }
                }
                Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.End) {
                    TextButton(onClick = onDismiss) { Text("Cancel") }
                }
            }
        }
    }
}
