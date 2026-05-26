from pydantic import BaseModel, Field


class WeChatCredentialsIn(BaseModel):
    app_id: str
    app_secret: str


class WeChatPreviewRequest(BaseModel):
    wxname: str = Field(description="WeChat user wxname/openid to receive preview")


class WeChatPublishResponse(BaseModel):
    publish_id: str | None = None
    errcode: int = 0
    errmsg: str = "ok"
