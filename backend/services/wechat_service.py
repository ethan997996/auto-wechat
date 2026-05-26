import time
import httpx
from datetime import datetime
from cryptography.fernet import Fernet
from ..config import settings
from ..database import async_session
from sqlalchemy import text


class WeChatService:
    BASE_URL = "https://api.weixin.qq.com"

    def __init__(self):
        self.app_id = settings.wechat_app_id
        self.app_secret = settings.wechat_app_secret
        self._access_token: str | None = None
        self._token_expires_at: float = 0.0

    async def get_access_token(self) -> str:
        """Get a valid access token, refreshing if necessary."""
        if self._access_token and time.time() < self._token_expires_at - 300:
            return self._access_token

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                f"{self.BASE_URL}/cgi-bin/token",
                params={
                    "grant_type": "client_credential",
                    "appid": self.app_id,
                    "secret": self.app_secret,
                },
            )
            data = response.json()
            if "errcode" in data and data["errcode"] != 0:
                raise Exception(f"WeChat token error: {data.get('errmsg', 'unknown')}")

            self._access_token = data["access_token"]
            self._token_expires_at = time.time() + data["expires_in"]
            return self._access_token

    async def upload_permanent_material(self, filepath: str, material_type: str = "image") -> dict:
        """Upload an image as permanent material.

        Returns: {"media_id": "...", "url": "..."}
        """
        token = await self.get_access_token()
        async with httpx.AsyncClient(timeout=60.0) as client:
            with open(filepath, "rb") as f:
                response = await client.post(
                    f"{self.BASE_URL}/cgi-bin/material/add_material",
                    params={"access_token": token, "type": material_type},
                    files={"media": f},
                )
            data = response.json()
            if "errcode" in data and data.get("errcode") != 0:
                raise Exception(f"WeChat upload error [{data.get('errcode')}]: {data.get('errmsg', 'unknown')}")
            return data

    async def add_draft(
        self,
        title: str,
        content_html: str,
        thumb_media_id: str,
        need_open_comment: int = 1,
        only_fans_can_comment: int = 0,
    ) -> str:
        """Create a draft in WeChat. Returns the draft media_id."""
        token = await self.get_access_token()
        payload = {
            "articles": [
                {
                    "title": title,
                    "thumb_media_id": thumb_media_id,
                    "content": content_html,
                    "need_open_comment": need_open_comment,
                    "only_fans_can_comment": only_fans_can_comment,
                }
            ]
        }
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{self.BASE_URL}/cgi-bin/draft/add",
                params={"access_token": token},
                json=payload,
            )
            data = response.json()
            if "errcode" in data and data.get("errcode") != 0:
                raise Exception(f"WeChat draft error [{data.get('errcode')}]: {data.get('errmsg', 'unknown')}")
            return data["media_id"]

    async def preview_draft(self, media_id: str, wxname: str = None) -> dict:
        """Send a preview of the draft to a test user."""
        token = await self.get_access_token()
        wxname = wxname or settings.preview_wxname
        payload = {
            "touser": wxname,
            "mpnews": {"media_id": media_id},
            "msgtype": "mpnews",
        }
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{self.BASE_URL}/cgi-bin/message/mass/preview",
                params={"access_token": token},
                json=payload,
            )
            return response.json()

    async def publish(self, media_id: str) -> dict:
        """Publish the draft."""
        token = await self.get_access_token()
        payload = {"media_id": media_id}
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{self.BASE_URL}/cgi-bin/freepublish/submit",
                params={"access_token": token},
                json=payload,
            )
            data = response.json()
            if "errcode" in data and data.get("errcode") != 0:
                raise Exception(f"WeChat publish error [{data.get('errcode')}]: {data.get('errmsg', 'unknown')}")
            return data

    async def get_publish_status(self, publish_id: str) -> dict:
        """Check publish status."""
        token = await self.get_access_token()
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{self.BASE_URL}/cgi-bin/freepublish/get",
                params={"access_token": token},
                json={"publish_id": publish_id},
            )
            return response.json()

    async def delete_draft(self, media_id: str) -> dict:
        """Delete a draft."""
        token = await self.get_access_token()
        payload = {"media_id": media_id}
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{self.BASE_URL}/cgi-bin/draft/delete",
                params={"access_token": token},
                json=payload,
            )
            return response.json()


wechat_service = WeChatService()
