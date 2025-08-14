
from __future__ import annotations
import requests, datetime as dt
from typing import List, Dict, Any

# TikTok Open API: Display API video.list (v1/v2) requires user auth and scopes (e.g., video.list).
# المرجع: https://developers.tiktok.com/doc/display-api-get-started/ و https://developers.tiktok.com/doc/tiktok-api-v1-video-list

class TikTokConnector:
    def __init__(self, access_token: str, base_url: str = "https://open-api.tiktok.com"):
        self.access_token = access_token
        self.base = base_url.rstrip("/")

    def fetch_recent(self, since: dt.datetime | None = None, max_count: int = 20) -> List[Dict[str, Any]]:
        url = f"{self.base}/video/list/"
        payload = {
            "cursor": 0,
            "max_count": max_count
        }
        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }
        items: List[Dict[str, Any]] = []
        while True:
            r = requests.post(url, headers=headers, json=payload, timeout=30)
            if r.status_code == 401:
                # Unauthorized; likely invalid/expired token
                return items
            r.raise_for_status()
            data = r.json()
            videos = data.get("data", {}).get("videos", [])
            for v in videos:
                create_time = v.get("create_time")
                ts = dt.datetime.fromtimestamp(create_time, tz=dt.timezone.utc) if create_time else None
                if since and ts and ts <= since:
                    return items
                vid = v.get("id") or v.get("video_id") or ""
                share_url = v.get("share_url") or v.get("video_url") or ""
                cover = v.get("cover_image_url") or ""
                title = v.get("title") or v.get("video_description") or ""
                items.append({
                    "external_id": vid,
                    "permalink": share_url,
                    "title": title[:250] if title else "",
                    "caption": title or "",
                    "media_url": cover,
                    "media_type": "video",
                    "published_at": ts or dt.datetime.now(dt.timezone.utc),
                })
            if not data.get("data", {}).get("has_more"):
                break
            payload["cursor"] = data.get("data", {}).get("cursor", 0)
        return items
