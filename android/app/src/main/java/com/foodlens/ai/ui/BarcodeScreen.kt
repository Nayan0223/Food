package com.foodlens.ai.ui

import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.Button
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import com.foodlens.ai.data.ApiClient
import com.foodlens.ai.data.BarcodeProduct
import com.foodlens.ai.data.SessionStore
import kotlinx.coroutines.launch

@Composable
fun BarcodeScreen(
    session: SessionStore,
    onBack: () -> Unit
) {
    var barcode by remember { mutableStateOf("") }
    var loading by remember { mutableStateOf(false) }
    var error by remember { mutableStateOf<String?>(null) }
    var product by remember { mutableStateOf<BarcodeProduct?>(null) }
    val scope = rememberCoroutineScope()

    fun lookUp() {
        val code = barcode.trim()
        error = null
        if (code.length !in 8..14 || !code.all { it.isDigit() }) {
            error = "Enter the 8 to 14 digit number under the barcode"
            return
        }
        val token = session.token ?: run {
            error = "Please sign in again"
            return
        }
        loading = true
        product = null
        scope.launch {
            try {
                product = ApiClient.barcode(session.baseUrl, token, code)
            } catch (e: Exception) {
                error = e.message ?: "Barcode lookup failed"
            } finally {
                loading = false
            }
        }
    }

    ScreenColumn(
        title = "Barcode scanner",
        subtitle = "Packaged food from Open Food Facts",
        onBack = onBack
    ) {
        WarningBanner(
            "Type the number below the barcode on the packet. Product data comes from Open Food Facts and may be incomplete. Always read the label for allergens."
        )
        VSpacer(16.dp)
        OutlinedTextField(
            value = barcode,
            onValueChange = { barcode = it.filter { ch -> ch.isDigit() }.take(14) },
            label = { Text("Barcode number (for example 3017620422003)") },
            singleLine = true,
            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
            modifier = Modifier.fillMaxWidth()
        )
        VSpacer(8.dp)
        ErrorText(error)
        Button(
            onClick = { lookUp() },
            enabled = !loading,
            modifier = Modifier.fillMaxWidth().height(50.dp)
        ) {
            if (loading) {
                CircularProgressIndicator(
                    color = MaterialTheme.colorScheme.onPrimary,
                    strokeWidth = 2.dp,
                    modifier = Modifier.height(20.dp)
                )
            } else {
                Text("Look up product")
            }
        }

        val p = product
        if (p != null) {
            SectionTitle(p.name)
            InfoCard {
                if (!p.brand.isNullOrBlank()) KeyValueRow("Brand", p.brand)
                if (!p.quantity.isNullOrBlank()) KeyValueRow("Quantity", p.quantity)
                KeyValueRow("Barcode", p.barcode)
                VSpacer(8.dp)
                Text(
                    "Ingredients from the label",
                    style = MaterialTheme.typography.titleSmall,
                    fontWeight = FontWeight.Bold
                )
                Text(
                    p.ingredientsText?.takeIf { it.isNotBlank() }
                        ?: "No ingredient text is available for this product.",
                    style = MaterialTheme.typography.bodySmall
                )
                VSpacer(8.dp)
                Text(
                    "Allergens on the label",
                    style = MaterialTheme.typography.titleSmall,
                    fontWeight = FontWeight.Bold
                )
                Text(
                    if (p.allergens.isEmpty()) "No allergens listed. This does not mean the product is allergen-free."
                    else p.allergens.joinToString(", ") { it.removePrefix("en:").replace('-', ' ') },
                    style = MaterialTheme.typography.bodySmall,
                    color = if (p.allergens.isEmpty()) MaterialTheme.colorScheme.onSurfaceVariant else DangerRed
                )
                VSpacer(8.dp)
                Text(
                    "Nutrition per 100 g / 100 ml (from label)",
                    style = MaterialTheme.typography.titleSmall,
                    fontWeight = FontWeight.Bold
                )
                VSpacer(6.dp)
                MacroRow(p.nutrition)
                VSpacer(6.dp)
                KeyValueRow("Fibre", "${formatNumber(p.nutrition.fiber)} g")
                KeyValueRow("Sugar", "${formatNumber(p.nutrition.sugar)} g")
                KeyValueRow("Sodium", "${formatNumber(p.nutrition.sodium)} g")
            }
        }
    }
}

@Composable
private fun VSpacer(height: androidx.compose.ui.unit.Dp) {
    androidx.compose.foundation.layout.Spacer(Modifier.height(height))
}
