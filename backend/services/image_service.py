import os
import httpx
from pathlib import Path
from io import BytesIO
from PIL import Image
from ..config import settings

DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"
IMAGES_DIR = DATA_DIR / "images"


class ImageService:
    BASE_URL = "https://api.unsplash.com"

    def __init__(self):
        self.access_key = settings.unsplash_access_key
        IMAGES_DIR.mkdir(parents=True, exist_ok=True)

    async def search_photos(self, query: str, page: int = 1, per_page: int = 10) -> dict:
        """Search Unsplash for photos."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                f"{self.BASE_URL}/search/photos",
                params={
                    "query": query,
                    "page": page,
                    "per_page": per_page,
                    "orientation": "landscape",
                    "client_id": self.access_key,
                },
            )
            response.raise_for_status()
            return response.json()

    async def download_and_resize(
        self,
        image_url: str,
        target_width: int = 900,
        target_height: int = 500,
        crop: bool = True,
    ) -> str:
        """Download an image, resize/crop for WeChat, and save locally.

        Returns the local file path.
        """
        import hashlib
        from datetime import datetime

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(image_url)
            response.raise_for_status()

        img = Image.open(BytesIO(response.content))
        img = img.convert("RGB")

        if crop:
            # Center crop to target aspect ratio
            target_ratio = target_width / target_height
            current_ratio = img.width / img.height

            if current_ratio > target_ratio:
                new_width = int(img.height * target_ratio)
                left = (img.width - new_width) // 2
                img = img.crop((left, 0, left + new_width, img.height))
            elif current_ratio < target_ratio:
                new_height = int(img.width / target_ratio)
                top = (img.height - new_height) // 2
                img = img.crop((0, top, img.width, top + new_height))

            img = img.resize((target_width, target_height), Image.LANCZOS)
        else:
            max_width = target_width
            if img.width > max_width:
                ratio = max_width / img.width
                new_height = int(img.height * ratio)
                img = img.resize((max_width, new_height), Image.LANCZOS)

        url_hash = hashlib.md5(image_url.encode()).hexdigest()[:12]
        timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
        filename = f"{timestamp}_{url_hash}.jpg"
        filepath = IMAGES_DIR / filename
        img.save(filepath, "JPEG", quality=90)

        return str(filepath)


image_service = ImageService()
