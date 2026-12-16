package com.foodlens.ai.ui

import android.content.Context
import android.net.Uri
import android.provider.OpenableColumns
import android.widget.Toast
import androidx.activity.compose.BackHandler
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.platform.LocalContext
import androidx.core.content.FileProvider
import com.foodlens.ai.data.ScanResult
import com.foodlens.ai.data.SessionStore
import java.io.File

sealed interface Screen {
    data object Splash : Screen
    data object Login : Screen
    data object Home : Screen
    data object Search : Screen
    data class Processing(val uri: Uri, val fileName: String, val mimeType: String) : Screen
    data class Recognition(val scan: ScanResult) : Screen
    data class FoodDetail(val foodId: Int, val foodName: String?) : Screen
    data object History : Screen
    data object Barcode : Screen
    data object Profile : Screen
}

@Composable
fun FoodLensApp(session: SessionStore) {
    val context = LocalContext.current
    var screen by remember { mutableStateOf<Screen>(Screen.Splash) }
    val backStack = remember { mutableStateListOf<Screen>() }
    var cameraUri by remember { mutableStateOf<Uri?>(null) }

    fun navigate(next: Screen) {
        backStack.add(screen)
        screen = next
    }

    fun goBack() {
        screen = if (backStack.isNotEmpty()) backStack.removeAt(backStack.lastIndex) else Screen.Home
    }

    fun resetTo(next: Screen) {
        backStack.clear()
        screen = next
    }

    val galleryLauncher = rememberLauncherForActivityResult(ActivityResultContracts.GetContent()) { uri ->
        if (uri != null) {
            val name = displayName(context, uri)
            val mime = context.contentResolver.getType(uri) ?: "image/jpeg"
            navigate(Screen.Processing(uri, name, mime))
        }
    }

    val cameraLauncher = rememberLauncherForActivityResult(ActivityResultContracts.TakePicture()) { success ->
        val uri = cameraUri
        if (success && uri != null) {
            navigate(Screen.Processing(uri, "camera_photo.jpg", "image/jpeg"))
        } else {
            Toast.makeText(context, "Photo was not taken", Toast.LENGTH_SHORT).show()
        }
    }

    fun takePhoto() {
        try {
            val dir = File(context.cacheDir, "images").apply { mkdirs() }
            val file = File(dir, "capture_${System.currentTimeMillis()}.jpg")
            val uri = FileProvider.getUriForFile(context, "${context.packageName}.fileprovider", file)
            cameraUri = uri
            cameraLauncher.launch(uri)
        } catch (e: Exception) {
            Toast.makeText(context, "Could not open the camera", Toast.LENGTH_SHORT).show()
        }
    }

    BackHandler(
        enabled = screen != Screen.Home && screen != Screen.Splash && screen != Screen.Login
    ) {
        if (screen is Screen.Processing) {
            // Do not keep a half-finished upload on the back stack.
            goBack()
        } else {
            goBack()
        }
    }

    when (val current = screen) {
        is Screen.Splash -> SplashScreen(
            onDone = { resetTo(if (session.isLoggedIn) Screen.Home else Screen.Login) }
        )

        is Screen.Login -> LoginScreen(
            session = session,
            onLoggedIn = { resetTo(Screen.Home) }
        )

        is Screen.Home -> HomeScreen(
            session = session,
            onCamera = { takePhoto() },
            onGallery = { galleryLauncher.launch("image/*") },
            onSearch = { navigate(Screen.Search) },
            onBarcode = { navigate(Screen.Barcode) },
            onHistory = { navigate(Screen.History) },
            onProfile = { navigate(Screen.Profile) },
            onFood = { id, name -> navigate(Screen.FoodDetail(id, name)) },
            onScan = { scan -> navigate(Screen.Recognition(scan)) }
        )

        is Screen.Processing -> ProcessingScreen(
            session = session,
            uri = current.uri,
            fileName = current.fileName,
            mimeType = current.mimeType,
            onDone = { scan -> screen = Screen.Recognition(scan) },
            onBack = { goBack() }
        )

        is Screen.Recognition -> RecognitionScreen(
            session = session,
            initialScan = current.scan,
            onBack = { goBack() },
            onOpenFood = { id, name -> navigate(Screen.FoodDetail(id, name)) }
        )

        is Screen.FoodDetail -> FoodDetailScreen(
            session = session,
            foodId = current.foodId,
            onBack = { goBack() }
        )

        is Screen.Search -> SearchScreen(
            session = session,
            onBack = { goBack() },
            onOpenFood = { id, name -> navigate(Screen.FoodDetail(id, name)) }
        )

        is Screen.History -> HistoryScreen(
            session = session,
            onBack = { goBack() },
            onOpenScan = { scan -> navigate(Screen.Recognition(scan)) }
        )

        is Screen.Barcode -> BarcodeScreen(
            session = session,
            onBack = { goBack() }
        )

        is Screen.Profile -> ProfileScreen(
            session = session,
            onBack = { goBack() },
            onLoggedOut = { resetTo(Screen.Login) }
        )
    }
}

private fun displayName(context: Context, uri: Uri): String {
    try {
        context.contentResolver
            .query(uri, arrayOf(OpenableColumns.DISPLAY_NAME), null, null, null)
            ?.use { cursor ->
                if (cursor.moveToFirst()) {
                    val index = cursor.getColumnIndex(OpenableColumns.DISPLAY_NAME)
                    if (index >= 0) {
                        val name = cursor.getString(index)
                        if (!name.isNullOrBlank()) return name
                    }
                }
            }
    } catch (e: Exception) {
        // Fall back to the last path part.
    }
    return uri.lastPathSegment?.substringAfterLast('/') ?: "food_image.jpg"
}
