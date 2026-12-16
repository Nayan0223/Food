# Food

## FoodLens AI — Scan Food. Discover Everything.

AI Food Scanner & Smart Food Information System.

A user takes a food photo or uploads one from the gallery. The app identifies the food, shows likely ingredients, estimated nutrition, allergens and recipes, and lets the user correct the result.

### Planned stack

| Layer | Technology |
|---|---|
| Mobile | Kotlin + Jetpack Compose (Android) |
| Backend | Python + FastAPI |
| Database | PostgreSQL + SQLAlchemy |
| AI | Food-specific vision model |
| Nutrition data | USDA FoodData Central, Open Food Facts, curated Indian food data |
| Image processing | Pillow |
| Authentication | JWT email + password |
| Deployment | Docker |
| Tests | Pytest |

### Main modules

1. AI Food Scanner
2. Nutrition Analyzer
3. Ingredient Detector
4. Allergen Information
5. Recipe Finder
6. Food History
7. Barcode Scanner
8. AI Food Assistant

## Backend (works now)

Location: `backend/`

What works:

- Register, login and current user (JWT)
- Curated food database: 16 Indian dishes with regional names (English, Hindi, Gujarati), ingredients, nutrition per 100 g, allergens with evidence and recipes
- Food search, food details, nutrition and recipe endpoints
- Photo scan: validates JPEG/PNG/WEBP up to 8 MB, saves the image, predicts dishes, creates a scan with null nutrition until confirmed
- Confirm scan: user sets food and portion grams, backend calculates nutrition and meal totals
- History: list, search, add note, delete
- Favorites
- Barcode lookup with Open Food Facts
- Admin API: create, update and delete foods; add aliases, ingredients, allergens, nutrition, recipes; usage stats

### Run locally

```bash
cd backend
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m app.seed
.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000/docs for the API documentation.

Default admin (change in `.env`): `admin@foodlens.ai` / `admin12345`.

By default the database is a local SQLite file (`backend/foodlens.db`). Set `DATABASE_URL` to use PostgreSQL. For Docker, see `backend/docker-compose.yml`.

### AI recognition

Set `VISION_API_URL` and `VISION_API_KEY` to use an external food vision endpoint. The backend sends `{"image_base64", "filename"}` and expects `{"foods": [{"name", "confidence"}]}`.

Without it, a demo recognizer is used. It guesses from the filename (for example `gujarati_thali.jpg`) or returns low-confidence common dishes. Demo results are not real AI predictions and always need user confirmation.

### Tests

```bash
cd backend
.venv/bin/python -m pytest -q
```

## Android app (works now)

Location: `android/`

Kotlin + Jetpack Compose app with these screens:

- Splash screen
- Login and Register (email + password, editable server URL)
- Home: search, camera, gallery, barcode, history, recent scans, popular foods
- Photo scan: gallery pick or system camera, upload with progress, retry on error
- Scan results: detected dishes with confidence, portion in grams, change dish, view details, calculated per-dish and meal totals
- Food details: description, Hindi/Gujarati names, nutrition per 100 g, ingredients, allergens with evidence, recipes, favorites
- Search foods (English, Hindi, Gujarati names)
- Food history: search, open a scan, add a personal note, delete
- Barcode: enter the barcode number, show product data from Open Food Facts
- Profile: server URL, privacy notes, sign out

### Build the APK

Use Android Studio, or run from the terminal with the JDK that comes with Android Studio:

```bash
cd android
export JAVA_HOME="/Applications/Android Studio.app/Contents/jbr/Contents/Home"
export ANDROID_HOME="$HOME/Library/Android/sdk"
./gradlew assembleDebug
```

The APK is at `android/app/build/outputs/apk/debug/app-debug.apk`.

### Run the app

1. Start the backend (see above).
2. Start an Android emulator and install the APK:

```bash
adb install -r android/app/build/outputs/apk/debug/app-debug.apk
```

3. In the emulator, the default server URL `http://10.0.2.2:8000` points to your computer. If it cannot connect, run `adb reverse tcp:8000 tcp:8000` and set the server URL to `http://127.0.0.1:8000`.
4. On a real phone, set the server URL to your computer's Wi-Fi IP, for example `http://192.168.1.20:8000`. Start the backend with `--host 0.0.0.0` for that case.
5. Sign in with the admin account, or create a new account.

### Main endpoints

| Method | Endpoint | Function |
|---|---|---|
| POST | `/auth/register` | Register user |
| POST | `/auth/login` | Login |
| POST | `/food/scan` | Upload and analyze photo (auth) |
| POST | `/food/confirm` | Confirm dishes and portions, calculate nutrition |
| GET | `/food/{id}` | Food details |
| GET | `/food/search?q=` | Search foods |
| GET | `/food/{id}/nutrition` | Nutrition per 100 g |
| GET | `/food/{id}/recipe` | Recipes |
| POST | `/barcode/scan` | Look up barcode (auth) |
| GET / PATCH / DELETE | `/history`, `/history/{id}` | History, note, delete |
| GET / POST / DELETE | `/favorites` | Favorites |
| POST / PUT / DELETE | `/admin/foods...` | Admin food management |
| GET | `/admin/stats` | Usage statistics |
