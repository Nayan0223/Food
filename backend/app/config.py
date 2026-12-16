import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings:
    database_url: str = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'foodlens.db'}")
    jwt_secret: str = os.getenv("JWT_SECRET", "dev-secret-change-me")
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = int(os.getenv("JWT_EXPIRE_MINUTES", "10080"))
    upload_dir: Path = Path(os.getenv("UPLOAD_DIR", str(BASE_DIR / "uploads")))
    max_upload_bytes: int = int(os.getenv("MAX_UPLOAD_BYTES", str(8 * 1024 * 1024)))
    allowed_image_types: tuple = ("image/jpeg", "image/png", "image/webp")
    admin_email: str = os.getenv("ADMIN_EMAIL", "admin@foodlens.ai")
    admin_password: str = os.getenv("ADMIN_PASSWORD", "admin12345")
    # Optional external vision endpoint. If empty, the demo recognizer is used.
    vision_api_url: str = os.getenv("VISION_API_URL", "")
    vision_api_key: str = os.getenv("VISION_API_KEY", "")


settings = Settings()
