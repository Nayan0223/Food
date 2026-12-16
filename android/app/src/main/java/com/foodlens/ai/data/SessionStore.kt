package com.foodlens.ai.data

import android.content.Context
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue

class SessionStore(context: Context) {
    private val prefs = context.applicationContext
        .getSharedPreferences("foodlens_session", Context.MODE_PRIVATE)

    var token by mutableStateOf(prefs.getString("token", null))
        private set
    var userName by mutableStateOf(prefs.getString("name", "") ?: "")
        private set
    var userEmail by mutableStateOf(prefs.getString("email", "") ?: "")
        private set
    var isAdmin by mutableStateOf(prefs.getBoolean("is_admin", false))
        private set
    var baseUrl by mutableStateOf(prefs.getString("base_url", DEFAULT_BASE_URL) ?: DEFAULT_BASE_URL)
        private set

    val isLoggedIn: Boolean get() = token != null

    fun saveAuth(token: String, user: User) {
        this.token = token
        userName = user.name
        userEmail = user.email
        isAdmin = user.isAdmin
        prefs.edit()
            .putString("token", token)
            .putString("name", user.name)
            .putString("email", user.email)
            .putBoolean("is_admin", user.isAdmin)
            .apply()
    }

    fun updateBaseUrl(url: String) {
        val cleaned = url.trim().ifBlank { DEFAULT_BASE_URL }.trimEnd('/')
        baseUrl = cleaned
        prefs.edit().putString("base_url", cleaned).apply()
    }

    fun clear() {
        token = null
        userName = ""
        userEmail = ""
        isAdmin = false
        prefs.edit().remove("token").remove("name").remove("email").remove("is_admin").apply()
    }

    companion object {
        // 10.0.2.2 is the computer's localhost from the Android emulator.
        // On a real phone, change this to your computer's Wi-Fi IP address.
        const val DEFAULT_BASE_URL = "http://10.0.2.2:8000"
    }
}
