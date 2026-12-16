package com.foodlens.ai.ui

import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import com.foodlens.ai.data.SessionStore

@Composable
fun ProfileScreen(
    session: SessionStore,
    onBack: () -> Unit,
    onLoggedOut: () -> Unit
) {
    var serverUrl by remember { mutableStateOf(session.baseUrl) }
    var savedMessage by remember { mutableStateOf<String?>(null) }

    ScreenColumn(title = "Profile", subtitle = "Account and preferences", onBack = onBack) {
        InfoCard {
            Text(
                session.userName.ifBlank { "Food explorer" },
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold
            )
            Text(
                session.userEmail,
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant
            )
            if (session.isAdmin) {
                Text(
                    "Admin account",
                    style = MaterialTheme.typography.labelSmall,
                    color = MaterialTheme.colorScheme.primary
                )
            }
        }

        SectionTitle("Server connection")
        OutlinedTextField(
            value = serverUrl,
            onValueChange = { serverUrl = it; savedMessage = null },
            label = { Text("Server URL") },
            singleLine = true,
            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Uri),
            supportingText = { Text("Emulator: http://10.0.2.2:8000. Phone: use your computer's Wi-Fi IP and port 8000.") },
            modifier = Modifier.fillMaxWidth()
        )
        savedMessage?.let {
            Text(it, style = MaterialTheme.typography.labelSmall, color = SuccessGreen)
        }
        Spacer(Modifier.height(8.dp))
        Button(
            onClick = {
                session.updateBaseUrl(serverUrl)
                serverUrl = session.baseUrl
                savedMessage = "Server URL saved"
            },
            modifier = Modifier.fillMaxWidth().height(48.dp)
        ) {
            Text("Save server URL")
        }

        SectionTitle("Privacy and safety")
        InfoCard {
            Text(
                "• Your session token is stored only on this phone.\n" +
                    "• You can delete any scan from History.\n" +
                    "• Nutrition values are estimates, not medical advice.\n" +
                    "• A photo cannot confirm allergens. Always verify ingredients.",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant
            )
        }

        SectionTitle("FoodLens AI")
        Text(
            "Scan Food. Discover Everything.",
            style = MaterialTheme.typography.bodyMedium,
            color = MaterialTheme.colorScheme.secondary,
            fontWeight = FontWeight.SemiBold
        )

        Spacer(Modifier.height(20.dp))
        OutlinedButton(
            onClick = {
                session.clear()
                onLoggedOut()
            },
            modifier = Modifier.fillMaxWidth().height(48.dp)
        ) {
            Text("Sign out", color = DangerRed)
        }
    }
}
