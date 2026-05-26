from pydantic import BaseModel


class UnsplashPhoto(BaseModel):
    id: str
    description: str | None
    url_raw: str
    url_regular: str
    url_small: str
    width: int
    height: int
    photographer: str
    photographer_url: str


class ImageSearchResult(BaseModel):
    total: int
    results: list[UnsplashPhoto]


class ImageDownloadRequest(BaseModel):
    url: str
    width: int = 900
    height: int = 500
    crop: bool = True
