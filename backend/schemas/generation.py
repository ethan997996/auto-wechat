from pydantic import BaseModel, Field


class GenerationRequest(BaseModel):
    content_type: str = Field(default="product_review", description="Content type")
    topic: str | None = Field(default=None, description="Topic for the article")
    brand: str | None = Field(default=None, description="Camera brand")
    tone: str = Field(default="专业且亲和", description="Tone of the article")


class GenerationStatusResponse(BaseModel):
    status: str
    step: str
    progress: int
    message: str
    article_id: str | None = None
    error: str | None = None
