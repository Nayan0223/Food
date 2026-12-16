package com.foodlens.ai.ui

import android.net.Uri
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Button
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import com.foodlens.ai.data.ApiClient
import com.foodlens.ai.data.ScanResult
import com.foodlens.ai.data.SessionStore
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

@Composable
fun ProcessingScreen(
    session: SessionStore,
    uri: Uri,
    fileName: String,
    mimeType: String,
    onDone: (ScanResult) -> Unit,
    onBack: () -> Unit
) {
    val context = LocalContext.current
    var attempt by remember { mutableStateOf(0) }
    var error by remember { mutableStateOf<String?>(null) }
    var busy by remember { mutableStateOf(true) }

    LaunchedEffect(attempt) {
        busy = true
        error = null
        try {
            val token = session.token ?: throw IllegalStateException("Please sign in again")
            val bytes = withContext(Dispatchers.IO) {
                context.contentResolver.openInputStream(uri)?.use { it.readBytes() }
            } ?: throw IllegalStateException("Could not read the selected image")
            val scan = ApiClient.scan(session.baseUrl, token, bytes, fileName, mimeType)
            onDone(scan)
        } catch (e: Exception) {
            error = e.message ?: "The scan failed. Check the server URL and try again."
            busy = false
        }
    }

    ScreenColumn(
        title = "Analyzing food",
        subtitle = "FoodLens AI is looking at your photo",
        onBack = onBack
    ) {
        Column(
            modifier = Modifier.fillMaxSize().padding(24.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.Center
        ) {
            if (busy) {
                CircularProgressIndicator()
                Spacer(Modifier.height(18.dp))
                Text(
                    text = "Detecting dishes in the photo...",
                    style = MaterialTheme.typography.bodyLarge,
                    textAlign = TextAlign.Center
                )
            } else {
                Text(
                    text = error ?: "Something went wrong",
                    color = MaterialTheme.colorScheme.error,
                    textAlign = TextAlign.Center,
                    style = MaterialTheme.typography.bodyMedium
                )
                Spacer(Modifier.height(16.dp))
                Button(onClick = { attempt += 1 }) { Text("Try again") }
                Spacer(Modifier.height(4.dp))
                TextButton(onClick = onBack) { Text("Choose another photo") }
            }
        }
    }
}
