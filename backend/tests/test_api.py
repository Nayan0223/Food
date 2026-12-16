from conftest import make_image_bytes


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_register_and_login(client):
    res = client.post(
        "/auth/register",
        json={"name": "Asha", "email": "Asha@example.com", "password": "password123"},
    )
    assert res.status_code == 201
    body = res.json()
    assert body["user"]["email"] == "asha@example.com"
    assert body["access_token"]

    # Duplicate email is rejected.
    dup = client.post(
        "/auth/register",
        json={"name": "Asha", "email": "asha@example.com", "password": "password123"},
    )
    assert dup.status_code == 409

    login = client.post(
        "/auth/login", json={"email": "asha@example.com", "password": "password123"}
    )
    assert login.status_code == 200

    bad = client.post("/auth/login", json={"email": "asha@example.com", "password": "wrongpass1"})
    assert bad.status_code == 401


def test_me_requires_token(client, auth_headers):
    assert client.get("/auth/me").status_code == 401
    res = client.get("/auth/me", headers=auth_headers)
    assert res.status_code == 200
    assert res.json()["name"] == "Test User"


def test_search_and_food_details(client):
    res = client.get("/food/search", params={"q": "roti"})
    assert res.status_code == 200
    names = [f["name"] for f in res.json()]
    assert "Roti" in names

    # Search by Hindi alias.
    res = client.get("/food/search", params={"q": "दाल"})
    assert "Dal" in [f["name"] for f in res.json()]

    food_id = client.get("/food/search", params={"q": "Roti"}).json()[0]["id"]
    detail = client.get(f"/food/{food_id}").json()
    assert detail["nutrition"]["calories"] == 297
    assert any(i["name"] == "Whole wheat flour" for i in detail["ingredients"])
    assert any(a["allergen_name"] == "Gluten" for a in detail["allergens"])
    assert detail["recipes"]

    nutrition = client.get(f"/food/{food_id}/nutrition").json()
    assert nutrition["protein"] == 10.5
    recipe = client.get(f"/food/{food_id}/recipe").json()
    assert "knead" in recipe[0]["instructions"]

    assert client.get("/food/99999").status_code == 404


def test_scan_thali_confirm_and_nutrition(client, auth_headers):
    res = client.post(
        "/food/scan",
        headers=auth_headers,
        files={"image": ("gujarati_thali.jpg", make_image_bytes(), "image/jpeg")},
    )
    assert res.status_code == 201, res.text
    body = res.json()
    assert body["requires_user_confirmation"] is True
    names = [f["name"] for f in body["foods"]]
    assert names == ["Roti", "Dal", "Rice", "Sabzi", "Salad"]
    assert body["foods"][0]["confidence"] == 0.94
    # Nutrition is null until the user gives a portion.
    assert body["foods"][0]["portion_grams"] is None
    assert body["foods"][0]["nutrition"]["calories"] is None

    items = body["foods"]
    confirm = client.post(
        "/food/confirm",
        headers=auth_headers,
        json={
            "scan_id": body["scan_id"],
            "items": [
                {"scan_item_id": items[0]["id"], "portion_grams": 60},   # Roti
                {"scan_item_id": items[1]["id"], "portion_grams": 150},  # Dal
            ],
        },
    )
    assert confirm.status_code == 200, confirm.text
    confirmed = confirm.json()
    assert confirmed["requires_user_confirmation"] is False
    roti = confirmed["foods"][0]
    assert roti["nutrition"]["calories"] == round(297 * 60 / 100, 1)
    assert roti["nutrition"]["protein"] == round(10.5 * 60 / 100, 1)
    dal = confirmed["foods"][1]
    assert dal["nutrition"]["calories"] == round(116 * 150 / 100, 1)
    # Totals sum only items that have nutrition.
    assert confirmed["totals"]["calories"] == round(297 * 0.6 + 116 * 1.5, 1)
    # Rice was not confirmed, so it stays null.
    assert confirmed["foods"][2]["nutrition"]["calories"] is None


def test_scan_rejects_bad_files(client, auth_headers):
    res = client.post(
        "/food/scan",
        headers=auth_headers,
        files={"image": ("evil.jpg", b"not an image", "image/jpeg")},
    )
    assert res.status_code == 400
    res = client.post(
        "/food/scan",
        headers=auth_headers,
        files={"image": ("note.txt", b"hello", "text/plain")},
    )
    assert res.status_code == 415
    assert client.post(
        "/food/scan",
        files={"image": ("gujarati_thali.jpg", make_image_bytes(), "image/jpeg")},
    ).status_code == 401


def test_scan_unknown_food_and_manual_correction(client, auth_headers):
    res = client.post(
        "/food/scan",
        headers=auth_headers,
        files={"image": ("mystery_dish.jpg", make_image_bytes(), "image/jpeg")},
    )
    body = res.json()
    # Demo recognizer gives low-confidence guesses; user must confirm.
    assert body["requires_user_confirmation"] is True
    assert all(f["confidence"] < 0.5 for f in body["foods"])

    item_id = body["foods"][0]["id"]
    food_id = client.get("/food/search", params={"q": "Poha"}).json()[0]["id"]
    confirm = client.post(
        "/food/confirm",
        headers=auth_headers,
        json={
            "scan_id": body["scan_id"],
            "items": [{"scan_item_id": item_id, "food_id": food_id, "portion_grams": 200}],
        },
    )
    assert confirm.status_code == 200
    item = confirm.json()["foods"][0]
    assert item["name"] == "Poha"
    assert item["matched_name"] == "Poha"
    assert item["nutrition"]["calories"] == 300.0


def test_history_note_search_and_delete(client, auth_headers):
    client.post(
        "/food/scan",
        headers=auth_headers,
        files={"image": ("gujarati_thali.jpg", make_image_bytes(), "image/jpeg")},
    )
    history = client.get("/history", headers=auth_headers).json()
    assert len(history) == 1
    scan_id = history[0]["scan_id"]

    patched = client.patch(
        f"/history/{scan_id}", headers=auth_headers, json={"note": "Lunch at home"}
    )
    assert patched.status_code == 200
    assert patched.json()["note"] == "Lunch at home"

    assert len(client.get("/history", params={"q": "lunch"}, headers=auth_headers).json()) == 1
    assert len(client.get("/history", params={"q": "Roti"}, headers=auth_headers).json()) == 1
    assert len(client.get("/history", params={"q": "pizza"}, headers=auth_headers).json()) == 0

    # Another user cannot see or delete this scan.
    other = client.post(
        "/auth/register",
        json={"name": "Other", "email": "other@example.com", "password": "password123"},
    ).json()
    other_headers = {"Authorization": f"Bearer {other['access_token']}"}
    assert client.get("/history", headers=other_headers).json() == []
    assert client.delete(f"/history/{scan_id}", headers=other_headers).status_code == 404

    assert client.delete(f"/history/{scan_id}", headers=auth_headers).status_code == 204
    assert client.get("/history", headers=auth_headers).json() == []


def test_favorites(client, auth_headers):
    food_id = client.get("/food/search", params={"q": "Idli"}).json()[0]["id"]
    assert client.post("/favorites", headers=auth_headers, json={"food_id": food_id}).status_code == 201
    # Adding again is safe.
    assert client.post("/favorites", headers=auth_headers, json={"food_id": food_id}).status_code == 201
    favs = client.get("/favorites", headers=auth_headers).json()
    assert [f["name"] for f in favs] == ["Idli"]
    assert client.delete(f"/favorites/{food_id}", headers=auth_headers).status_code == 204
    assert client.get("/favorites", headers=auth_headers).json() == []
    assert client.post("/favorites", headers=auth_headers, json={"food_id": 99999}).status_code == 404


def test_barcode_validation(client, auth_headers):
    res = client.post("/barcode/scan", headers=auth_headers, json={"barcode": "abc"})
    assert res.status_code == 422
    assert client.post("/barcode/scan", json={"barcode": "3017620422003"}).status_code == 401


def test_admin_access_and_food_management(client, auth_headers, admin_headers):
    assert client.get("/admin/stats", headers=auth_headers).status_code == 403
    stats = client.get("/admin/stats", headers=admin_headers).json()
    assert stats["foods"] == 16
    assert stats["users"] == 2

    created = client.post(
        "/admin/foods",
        headers=admin_headers,
        json={
            "name": "Upma",
            "category": "Breakfast",
            "description": "Semolina breakfast dish.",
            "aliases": [{"language": "gu", "alias": "ઉપમા"}],
            "ingredients": [{"name": "Semolina", "quantity": "1 cup"}],
            "nutrition": {
                "serving_size": 100,
                "calories": 140,
                "protein": 3.5,
                "carbs": 22,
                "fat": 4,
            },
            "allergens": [{"allergen_name": "Gluten", "evidence": "Contains semolina (wheat)"}],
            "recipes": [{"title": "Rava Upma", "instructions": "Roast rava and cook with water.", "cooking_time": 20}],
        },
    )
    assert created.status_code == 201, created.text
    food_id = created.json()["id"]

    updated = client.put(
        f"/admin/foods/{food_id}", headers=admin_headers, json={"description": "Updated description"}
    )
    assert updated.json()["description"] == "Updated description"

    added = client.put(
        f"/admin/foods/{food_id}/nutrition",
        headers=admin_headers,
        json={"serving_size": 100, "calories": 150, "protein": 4, "carbs": 22, "fat": 4},
    )
    assert added.json()["nutrition"]["calories"] == 150

    alias_added = client.post(
        f"/admin/foods/{food_id}/aliases",
        headers=admin_headers,
        json={"language": "hi", "alias": "उपमा"},
    )
    assert alias_added.status_code == 201
    assert "Upma" in [f["name"] for f in client.get("/food/search", params={"q": "उपमा"}).json()]

    dup = client.post("/admin/foods", headers=admin_headers, json={"name": "upma"})
    assert dup.status_code == 409

    assert client.delete(f"/admin/foods/{food_id}", headers=admin_headers).status_code == 204
    assert client.get(f"/food/{food_id}").status_code == 404
