package com.foodlens.ai.data

import android.graphics.Bitmap
import android.graphics.BitmapFactory
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import org.json.JSONArray
import org.json.JSONObject
import java.io.ByteArrayOutputStream
import java.net.HttpURLConnection
import java.net.URL
import java.net.URLEncoder

data class ConfirmUpdate(
    val scanItemId: Int,
    val portionGrams: Double?,
    val foodId: Int? = null
)

object ApiClient {

    // ---------- Auth ----------
    suspend fun register(baseUrl: String, name: String, email: String, password: String): AuthResponse {
        val body = JSONObject()
            .put("name", name)
            .put("email", email)
            .put("password", password)
        val json = JSONObject(call("POST", "${base(baseUrl)}/auth/register", body = body))
        return parseAuth(json)
    }

    suspend fun login(baseUrl: String, email: String, password: String): AuthResponse {
        val body = JSONObject().put("email", email).put("password", password)
        val json = JSONObject(call("POST", "${base(baseUrl)}/auth/login", body = body))
        return parseAuth(json)
    }

    private fun parseAuth(json: JSONObject): AuthResponse {
        val user = json.getJSONObject("user")
        return AuthResponse(
            accessToken = json.getString("access_token"),
            user = User(
                id = user.getInt("id"),
                name = user.getString("name"),
                email = user.getString("email"),
                isAdmin = user.optBoolean("is_admin", false)
            )
        )
    }

    // ---------- Food ----------
    suspend fun search(baseUrl: String, query: String): List<FoodSummary> {
        val encoded = URLEncoder.encode(query, "UTF-8")
        val array = JSONArray(call("GET", "${base(baseUrl)}/food/search?q=$encoded"))
        return (0 until array.length()).map { parseFoodSummary(array.getJSONObject(it)) }
    }

    suspend fun getFood(baseUrl: String, foodId: Int): FoodDetail {
        return parseFoodDetail(JSONObject(call("GET", "${base(baseUrl)}/food/$foodId")))
    }

    suspend fun scan(
        baseUrl: String,
        token: String,
        imageBytes: ByteArray,
        fileName: String,
        mimeType: String
    ): ScanResult {
        val boundary = "----FoodLensAI${System.currentTimeMillis()}"
        val out = ByteArrayOutputStream()
        out.write("--$boundary\r\n".toByteArray())
        out.write(
            ("Content-Disposition: form-data; name=\"image\"; filename=\"${fileName.replace("\"", "")}\"\r\n")
                .toByteArray()
        )
        out.write("Content-Type: $mimeType\r\n\r\n".toByteArray())
        out.write(imageBytes)
        out.write("\r\n--$boundary--\r\n".toByteArray())
        val json = call(
            method = "POST",
            url = "${base(baseUrl)}/food/scan",
            token = token,
            rawBody = out.toByteArray(),
            contentType = "multipart/form-data; boundary=$boundary"
        )
        return parseScan(JSONObject(json))
    }

    suspend fun confirm(baseUrl: String, token: String, scanId: Int, updates: List<ConfirmUpdate>): ScanResult {
        val items = JSONArray()
        for (u in updates) {
            val item = JSONObject().put("scan_item_id", u.scanItemId)
            if (u.portionGrams != null) item.put("portion_grams", u.portionGrams)
            if (u.foodId != null) item.put("food_id", u.foodId)
            items.put(item)
        }
        val body = JSONObject().put("scan_id", scanId).put("items", items)
        val json = call("POST", "${base(baseUrl)}/food/confirm", token = token, body = body)
        return parseScan(JSONObject(json))
    }

    // ---------- History ----------
    suspend fun history(baseUrl: String, token: String, query: String = ""): List<ScanResult> {
        val encoded = URLEncoder.encode(query, "UTF-8")
        val array = JSONArray(call("GET", "${base(baseUrl)}/history?q=$encoded", token = token))
        return (0 until array.length()).map { parseScan(array.getJSONObject(it)) }
    }

    suspend fun updateNote(baseUrl: String, token: String, scanId: Int, note: String): ScanResult {
        val body = JSONObject().put("note", note)
        val json = call("PATCH", "${base(baseUrl)}/history/$scanId", token = token, body = body)
        return parseScan(JSONObject(json))
    }

    suspend fun deleteHistory(baseUrl: String, token: String, scanId: Int) {
        call("DELETE", "${base(baseUrl)}/history/$scanId", token = token)
    }

    // ---------- Favorites ----------
    suspend fun favorites(baseUrl: String, token: String): List<FoodSummary> {
        val array = JSONArray(call("GET", "${base(baseUrl)}/favorites", token = token))
        return (0 until array.length()).map { parseFoodSummary(array.getJSONObject(it)) }
    }

    suspend fun addFavorite(baseUrl: String, token: String, foodId: Int) {
        call("POST", "${base(baseUrl)}/favorites", token = token, body = JSONObject().put("food_id", foodId))
    }

    suspend fun removeFavorite(baseUrl: String, token: String, foodId: Int) {
        call("DELETE", "${base(baseUrl)}/favorites/$foodId", token = token)
    }

    // ---------- Barcode ----------
    suspend fun barcode(baseUrl: String, token: String, barcode: String): BarcodeProduct {
        val json = JSONObject(
            call("POST", "${base(baseUrl)}/barcode/scan", token = token, body = JSONObject().put("barcode", barcode))
        )
        val allergens = mutableListOf<String>()
        json.optJSONArray("allergens")?.let { arr ->
            for (i in 0 until arr.length()) allergens.add(arr.optString(i))
        }
        val nutrition = json.optJSONObject("nutrition_per_100g")?.let { parseNutrition(it) } ?: Nutrition()
        return BarcodeProduct(
            barcode = json.optString("barcode"),
            name = json.optString("name", "Unknown product"),
            brand = json.optStringOrNull("brand"),
            quantity = json.optStringOrNull("quantity"),
            ingredientsText = json.optStringOrNull("ingredients_text"),
            allergens = allergens,
            nutrition = nutrition
        )
    }

    // ---------- Images ----------
    suspend fun loadBitmap(url: String): Bitmap? = withContext(Dispatchers.IO) {
        try {
            val conn = URL(url).openConnection() as HttpURLConnection
            conn.connectTimeout = 15000
            conn.readTimeout = 20000
            val bytes = conn.inputStream.use { it.readBytes() }
            conn.disconnect()
            BitmapFactory.decodeByteArray(bytes, 0, bytes.size)
        } catch (e: Exception) {
            null
        }
    }

    // ---------- HTTP core ----------
    private fun base(baseUrl: String): String = baseUrl.trim().trimEnd('/')

    private suspend fun call(
        method: String,
        url: String,
        token: String? = null,
        body: JSONObject? = null,
        rawBody: ByteArray? = null,
        contentType: String? = null
    ): String = withContext(Dispatchers.IO) {
        val conn = URL(url).openConnection() as HttpURLConnection
        conn.requestMethod = method
        conn.connectTimeout = 15000
        conn.readTimeout = 40000
        conn.setRequestProperty("Accept", "application/json")
        if (token != null) conn.setRequestProperty("Authorization", "Bearer $token")
        when {
            rawBody != null -> {
                conn.doOutput = true
                conn.setRequestProperty("Content-Type", contentType ?: "application/octet-stream")
                conn.outputStream.use { it.write(rawBody) }
            }
            body != null -> {
                conn.doOutput = true
                conn.setRequestProperty("Content-Type", "application/json")
                conn.outputStream.use { it.write(body.toString().toByteArray(Charsets.UTF_8)) }
            }
        }
        val code = conn.responseCode
        val stream = if (code in 200..299) conn.inputStream else conn.errorStream
        val text = stream?.bufferedReader()?.use { it.readText() } ?: ""
        conn.disconnect()
        if (code !in 200..299) throw ApiException(errorMessage(code, text))
        text
    }

    private fun errorMessage(code: Int, text: String): String {
        return try {
            val obj = JSONObject(text)
            val detail = obj.opt("detail")
            when (detail) {
                is String -> detail
                is JSONArray -> detail.optJSONObject(0)?.optString("msg") ?: "Request failed ($code)"
                else -> "Request failed ($code)"
            }
        } catch (e: Exception) {
            if (code == 401) "Wrong email or password" else "Request failed ($code)"
        }
    }

    // ---------- JSON parsing ----------
    private fun JSONObject.optStringOrNull(key: String): String? =
        if (isNull(key)) null else optString(key).takeIf { it.isNotBlank() }

    private fun JSONObject.optDoubleOrNull(key: String): Double? =
        if (isNull(key)) null else optDouble(key).takeIf { !it.isNaN() }

    private fun JSONObject.optIntOrNull(key: String): Int? =
        if (isNull(key)) null else optInt(key)

    private fun parseNutrition(o: JSONObject): Nutrition = Nutrition(
        servingSize = o.optDoubleOrNull("serving_size") ?: 100.0,
        calories = o.optDoubleOrNull("calories"),
        protein = o.optDoubleOrNull("protein"),
        carbs = o.optDoubleOrNull("carbs"),
        fat = o.optDoubleOrNull("fat"),
        fiber = o.optDoubleOrNull("fiber"),
        sugar = o.optDoubleOrNull("sugar"),
        sodium = o.optDoubleOrNull("sodium")
    )

    private fun parseFoodSummary(o: JSONObject): FoodSummary = FoodSummary(
        id = o.getInt("id"),
        name = o.getString("name"),
        category = o.optStringOrNull("category"),
        description = o.optStringOrNull("description"),
        caloriesPer100g = o.optDoubleOrNull("calories_per_100g")
    )

    private fun parseFoodDetail(o: JSONObject): FoodDetail {
        val aliases = mutableListOf<FoodAlias>()
        o.optJSONArray("aliases")?.let { arr ->
            for (i in 0 until arr.length()) {
                val a = arr.getJSONObject(i)
                aliases.add(FoodAlias(a.optString("language", "en"), a.optString("alias")))
            }
        }
        val ingredients = mutableListOf<FoodIngredient>()
        o.optJSONArray("ingredients")?.let { arr ->
            for (i in 0 until arr.length()) {
                val ing = arr.getJSONObject(i)
                ingredients.add(
                    FoodIngredient(
                        name = ing.getString("name"),
                        quantity = ing.optStringOrNull("quantity"),
                        description = ing.optStringOrNull("description")
                    )
                )
            }
        }
        val allergens = mutableListOf<FoodAllergen>()
        o.optJSONArray("allergens")?.let { arr ->
            for (i in 0 until arr.length()) {
                val a = arr.getJSONObject(i)
                allergens.add(
                    FoodAllergen(
                        allergenName = a.optString("allergen_name"),
                        evidence = a.optString("evidence")
                    )
                )
            }
        }
        val recipes = mutableListOf<Recipe>()
        o.optJSONArray("recipes")?.let { arr ->
            for (i in 0 until arr.length()) {
                val r = arr.getJSONObject(i)
                recipes.add(
                    Recipe(
                        title = r.optStringOrNull("title"),
                        instructions = r.optString("instructions"),
                        cookingTime = r.optIntOrNull("cooking_time")
                    )
                )
            }
        }
        return FoodDetail(
            id = o.getInt("id"),
            name = o.getString("name"),
            category = o.optStringOrNull("category"),
            description = o.optStringOrNull("description"),
            aliases = aliases,
            ingredients = ingredients,
            nutrition = o.optJSONObject("nutrition")?.let { parseNutrition(it) },
            allergens = allergens,
            recipes = recipes
        )
    }

    private fun parseScan(o: JSONObject): ScanResult {
        val foods = mutableListOf<ScanItem>()
        o.optJSONArray("foods")?.let { arr ->
            for (i in 0 until arr.length()) {
                val f = arr.getJSONObject(i)
                foods.add(
                    ScanItem(
                        id = f.getInt("id"),
                        foodId = f.optIntOrNull("food_id"),
                        name = f.getString("name"),
                        matchedName = f.optStringOrNull("matched_name"),
                        confidence = f.optDoubleOrNull("confidence"),
                        portionGrams = f.optDoubleOrNull("portion_grams"),
                        nutrition = f.optJSONObject("nutrition")?.let { parseNutrition(it) } ?: Nutrition()
                    )
                )
            }
        }
        val empty = JSONObject()
        return ScanResult(
            scanId = o.getInt("scan_id"),
            status = o.optString("status", "completed"),
            imageUrl = o.optString("image_url", ""),
            requiresUserConfirmation = o.optBoolean("requires_user_confirmation", true),
            foods = foods,
            totals = parseNutrition(o.optJSONObject("totals") ?: empty),
            createdAt = o.optStringOrNull("created_at"),
            note = o.optStringOrNull("note")
        )
    }
}
