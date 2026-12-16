package com.foodlens.ai.ui

import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.foodlens.ai.data.ApiClient
import com.foodlens.ai.data.FoodSummary
import com.foodlens.ai.data.SessionStore
import kotlinx.coroutines.delay

@Composable
fun SearchScreen(
    session: SessionStore,
    onBack: () -> Unit,
    onOpenFood: (Int, String) -> Unit
) {
    var query by remember { mutableStateOf("") }
    var results by remember { mutableStateOf<List<FoodSummary>>(emptyList()) }
    var loading by remember { mutableStateOf(true) }
    var error by remember { mutableStateOf<String?>(null) }

    LaunchedEffect(query) {
        delay(300)
        loading = true
        error = null
        try {
            results = ApiClient.search(session.baseUrl, query)
        } catch (e: Exception) {
            error = e.message ?: "Could not search foods"
        }
        loading = false
    }

    ScreenColumn(
        title = "Search foods",
        subtitle = "English, Hindi and Gujarati names work",
        onBack = onBack
    ) {
        OutlinedTextField(
            value = query,
            onValueChange = { query = it },
            label = { Text("Food name (Roti, દાળ, Idli...)") },
            singleLine = true,
            modifier = Modifier.fillMaxWidth()
        )
        ErrorText(error, modifier = Modifier.padding(top = 6.dp))
        if (loading) {
            LoadingBox()
        } else if (results.isEmpty()) {
            EmptyState("No food matches \"$query\". Try another name.")
        } else {
            LazyColumn(modifier = Modifier.fillMaxSize().padding(top = 10.dp)) {
                items(results, key = { it.id }) { food ->
                    FoodSummaryCard(food = food, onClick = { onOpenFood(food.id, food.name) })
                }
            }
        }
    }
}
