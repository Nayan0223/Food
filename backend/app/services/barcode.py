"""Open Food Facts lookup for packaged food barcodes."""

from typing import Optional

import httpx

OPEN_FOOD_FACTS_URL = "https://world.openfoodfacts.org/api/v2/product/{barcode}.json"


class BarcodeLookupError(Exception):
    pass


def lookup_barcode(barcode: str) -> Optional[dict]:
    """Return product data, or None if the product is not found."""
    url = OPEN_FOOD_FACTS_URL.format(barcode=barcode)
    headers = {"User-Agent": "FoodLensAI/0.1 (student project)"}
    try:
        response = httpx.get(url, headers=headers, timeout=10)
    except httpx.HTTPError as exc:
        raise BarcodeLookupError(str(exc)) from exc
    if response.status_code == 404:
        return None
    response.raise_for_status()
    data = response.json()
    if data.get("status") != 1 or not data.get("product"):
        return None
    product = data["product"]
    nutriments = product.get("nutriments", {})
    return {
        "barcode": barcode,
        "name": product.get("product_name") or product.get("generic_name") or "Unknown product",
        "brand": product.get("brands"),
        "quantity": product.get("quantity"),
        "ingredients_text": product.get("ingredients_text"),
        "allergens": product.get("allergens_tags", []),
        "nutrition_per_100g": {
            "calories": nutriments.get("energy-kcal_100g"),
            "protein": nutriments.get("proteins_100g"),
            "carbs": nutriments.get("carbohydrates_100g"),
            "fat": nutriments.get("fat_100g"),
            "fiber": nutriments.get("fiber_100g"),
            "sugar": nutriments.get("sugars_100g"),
            "sodium": nutriments.get("sodium_100g"),
        },
        "source": "Open Food Facts",
    }
