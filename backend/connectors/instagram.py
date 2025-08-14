
from __future__ import annotations
import os, requests, datetime as dt
from typing import List, Dict, Any

# Instagram Graph API: /{ig-user-id}/media?fields=id,caption,media_type,media_url,permalink,timestamp
# المرجع: https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-user/media/

class InstagramConnector:
    def __init__(self, access_token: str, ig_user_id: str):
        self.access_token = access_token
        self.ig_user_id = ig_user_id
        self.base = "https://graph.facebook.com/v21.0"

    def fetch_recent(self, since: dt.datetime | None = None, limit: int = 25) -> List[Dict[str, Any]]:
        params = {
            "access_token": self.access_token,
            "fields": "id,caption,media_type,media_product_type,media_url,permalink,timestamp",
            "limit": limit,
        }
        url = f"{self.base}/{self.ig_user_id}/media"
        items = []
        while url:
            resp = requests.get(url, params=params if "?" not in url else None, timeout=30)
            resp.raise_for_status()
            data = resp.json()
            for m in data.get("data", []):
                # نحتفظ فقط بـ Reels: VIDEO + media_product_type == REELS
                if m.get("media_type") != "VIDEO" or m.get("media_product_type") != "REELS":
                    continue
                ts = dt.datetime.fromisoformat(m["timestamp"].replace("Z","+00:00"))
                if since and ts <= since:
                    return items
                items.append({
                    "external_id": m.get("id",""),
                    "permalink": m.get("permalink",""),
                    "title": (m.get("caption","") or "")[:120],
                    "caption": m.get("caption","") or "",
                    "media_url": m.get("media_url",""),
                    "media_type": m.get("media_type",""),
                    "published_at": ts,
                })
            paging = data.get("paging",{}).get("next")
            url = paging
            params = None
        return items
