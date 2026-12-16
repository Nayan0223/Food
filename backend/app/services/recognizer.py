"""Food recognition engine.

Stage A: image -> list of predicted dish names with confidence.

Two providers exist:
- External: set VISION_API_URL and VISION_API_KEY. The backend sends
  {"image_base64": ..., "filename": ...} and expects
  {"foods": [{"name": "...", "confidence": 0.9}]}.
- Demo: used when no external endpoint is set. It gives guesses from the
  filename, or low-confidence common dish guesses. All results need user
  confirmation. Demo results are not a real AI prediction.
"""

import base64
import logging
from dataclasses import dataclass
from typing import List

import httpx

from ..config import settings

logger = logging.getLogger(__name__)


@dataclass
class Prediction:
    name: str
    confidence: float


FILENAME_HINTS = {
    "thali": [
        ("Roti", 0.94),
        ("Dal", 0.89),
        ("Rice", 0.86),
        ("Sabzi", 0.82),
        ("Salad", 0.71),
    ],
    "roti": [("Roti", 0.92)],
    "chapati": [("Roti", 0.92)],
    "dal": [("Dal", 0.90)],
    "rice": [("Rice", 0.91)],
    "sabzi": [("Sabzi", 0.85)],
    "salad": [("Salad", 0.88)],
    "dhokla": [("Dhokla", 0.90)],
    "idli": [("Idli", 0.90)],
    "dosa": [("Masala Dosa", 0.89)],
    "samosa": [("Samosa", 0.91)],
    "paneer": [("Paneer Butter Masala", 0.87)],
    "khichdi": [("Khichdi", 0.88)],
    "poha": [("Poha", 0.88)],
    "thepla": [("Thepla", 0.87)],
    "undhiyu": [("Undhiyu", 0.86)],
    "chai": [("Masala Chai", 0.88)],
    "tea": [("Masala Chai", 0.85)],
}

GENERIC_GUESSES = [("Rice", 0.35), ("Roti", 0.32), ("Dal", 0.30)]


class DemoRecognizer:
    name = "demo"

    def recognize(self, image_bytes: bytes, filename: str) -> List[Prediction]:
        lower = (filename or "").lower()
        for key, guesses in FILENAME_HINTS.items():
            if key in lower:
                return [Prediction(n, c) for n, c in guesses]
        return [Prediction(n, c) for n, c in GENERIC_GUESSES]


class ExternalRecognizer:
    name = "external"

    def recognize(self, image_bytes: bytes, filename: str) -> List[Prediction]:
        payload = {
            "image_base64": base64.b64encode(image_bytes).decode(),
            "filename": filename,
        }
        headers = {"Authorization": f"Bearer {settings.vision_api_key}"}
        try:
            response = httpx.post(
                settings.vision_api_url, json=payload, headers=headers, timeout=30
            )
            response.raise_for_status()
            data = response.json()
        except Exception as exc:  # network or bad response
            logger.warning("Vision API failed: %s", exc)
            return []
        results = []
        for item in data.get("foods", []):
            name = str(item.get("name", "")).strip()
            if not name:
                continue
            confidence = float(item.get("confidence", 0.0))
            results.append(Prediction(name, max(0.0, min(1.0, confidence))))
        return results


def get_recognizer():
    if settings.vision_api_url:
        return ExternalRecognizer()
    return DemoRecognizer()
