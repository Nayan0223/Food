package com.foodlens.ai.ui

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Delete
import androidx.compose.material.icons.filled.Edit
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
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
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.foodlens.ai.data.ApiClient
import com.foodlens.ai.data.ScanResult
import com.foodlens.ai.data.SessionStore
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch

@Composable
fun HistoryScreen(
    session: SessionStore,
    onBack: () -> Unit,
    onOpenScan: (ScanResult) -> Unit
) {
    var query by remember { mutableStateOf("") }
    var scans by remember { mutableStateOf<List<ScanResult>>(emptyList()) }
    var loading by remember { mutableStateOf(true) }
    var error by remember { mutableStateOf<String?>(null) }
    var noteFor by remember { mutableStateOf<ScanResult?>(null) }
    var noteText by remember { mutableStateOf("") }
    var confirmDelete by remember { mutableStateOf<ScanResult?>(null) }
    var reloadKey by remember { mutableStateOf(0) }
    val scope = rememberCoroutineScope()

    LaunchedEffect(query, reloadKey) {
        val token = session.token ?: return@LaunchedEffect
        delay(250)
        loading = true
        error = null
        try {
            scans = ApiClient.history(session.baseUrl, token, query)
        } catch (e: Exception) {
            error = e.message ?: "Could not load history"
        }
        loading = false
    }

    ScreenColumn(
        title = "Food history",
        subtitle = "Your saved scans",
        onBack = onBack
    ) {
        OutlinedTextField(
            value = query,
            onValueChange = { query = it },
            label = { Text("Search your scans (dish or note)") },
            singleLine = true,
            modifier = Modifier.fillMaxWidth()
        )
        ErrorText(error, modifier = Modifier.padding(top = 6.dp))
        if (loading) {
            LoadingBox()
        } else if (scans.isEmpty()) {
            EmptyState("No scans yet. Scan a food photo from the home screen.")
        } else {
            LazyColumn(modifier = Modifier.fillMaxSize().padding(top = 10.dp)) {
                items(scans, key = { it.scanId }) { scan ->
                    InfoCard(modifier = Modifier.padding(bottom = 10.dp).clickable { onOpenScan(scan) }) {
                        Row(verticalAlignment = Alignment.CenterVertically) {
                            RemoteImage(
                                url = fullImageUrl(session.baseUrl, scan.imageUrl),
                                modifier = Modifier.size(58.dp)
                            )
                            Spacer(Modifier.width(12.dp))
                            Column(modifier = Modifier.weight(1f)) {
                                Text(
                                    text = scan.foods.joinToString(", ") { it.name }.ifBlank { "Empty scan" },
                                    style = MaterialTheme.typography.titleSmall,
                                    fontWeight = FontWeight.Bold
                                )
                                Text(
                                    text = if (scan.requiresUserConfirmation) "Needs confirmation" else "Confirmed",
                                    style = MaterialTheme.typography.labelSmall,
                                    color = if (scan.requiresUserConfirmation) WarningOrange else SuccessGreen
                                )
                                val calories = scan.totals.calories
                                if (calories != null) {
                                    Text(
                                        "${formatNumber(calories)} kcal (estimated)",
                                        style = MaterialTheme.typography.labelSmall,
                                        color = MaterialTheme.colorScheme.onSurfaceVariant
                                    )
                                }
                                if (!scan.note.isNullOrBlank()) {
                                    Text(
                                        "Note: ${scan.note}",
                                        style = MaterialTheme.typography.labelSmall,
                                        color = MaterialTheme.colorScheme.onSurfaceVariant
                                    )
                                }
                            }
                            IconButton(onClick = {
                                noteFor = scan
                                noteText = scan.note.orEmpty()
                            }) {
                                Icon(Icons.Default.Edit, contentDescription = "Edit note")
                            }
                            IconButton(onClick = { confirmDelete = scan }) {
                                Icon(Icons.Default.Delete, contentDescription = "Delete scan", tint = DangerRed)
                            }
                        }
                    }
                }
            }
        }
    }

    val editing = noteFor
    if (editing != null) {
        AlertDialog(
            onDismissRequest = { noteFor = null },
            title = { Text("Personal note") },
            text = {
                OutlinedTextField(
                    value = noteText,
                    onValueChange = { noteText = it },
                    label = { Text("Note for this scan") },
                    modifier = Modifier.fillMaxWidth()
                )
            },
            confirmButton = {
                TextButton(onClick = {
                    val token = session.token
                    if (token != null) {
                        scope.launch {
                            try {
                                ApiClient.updateNote(session.baseUrl, token, editing.scanId, noteText.trim())
                                noteFor = null
                                reloadKey += 1
                            } catch (e: Exception) {
                                error = e.message ?: "Could not save note"
                                noteFor = null
                            }
                        }
                    }
                }) { Text("Save") }
            },
            dismissButton = {
                TextButton(onClick = { noteFor = null }) { Text("Cancel") }
            }
        )
    }

    val deleting = confirmDelete
    if (deleting != null) {
        AlertDialog(
            onDismissRequest = { confirmDelete = null },
            title = { Text("Delete this scan?") },
            text = { Text("The scan and its photo link will be removed from your history.") },
            confirmButton = {
                TextButton(onClick = {
                    val token = session.token
                    confirmDelete = null
                    if (token != null) {
                        scope.launch {
                            try {
                                ApiClient.deleteHistory(session.baseUrl, token, deleting.scanId)
                                reloadKey += 1
                            } catch (e: Exception) {
                                error = e.message ?: "Could not delete scan"
                            }
                        }
                    }
                }) { Text("Delete", color = DangerRed) }
            },
            dismissButton = {
                TextButton(onClick = { confirmDelete = null }) { Text("Cancel") }
            }
        )
    }
}
