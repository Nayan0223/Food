package com.foodlens.ai

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import com.foodlens.ai.data.SessionStore
import com.foodlens.ai.ui.FoodLensApp
import com.foodlens.ai.ui.FoodLensTheme

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        val session = SessionStore(applicationContext)
        setContent {
            FoodLensTheme {
                FoodLensApp(session)
            }
        }
    }
}
