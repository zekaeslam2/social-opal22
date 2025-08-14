
from __future__ import annotations
import requests, datetime as dt
from typing import List, Dict, Any

# X API v2: GET /2/users/:id/tweets (requires appropriate access & bearer token)
# المرجع: https://docs.x.com/fundamentals/authentication/guides/v2-authentication-mapping

class XConnector:
    def __init__(self, bearer_token: str, user_id: str):
        self.bearer = bearer_token
        self.user_id = user_id
        self.base = "https://api.x.com/2"

    def fetch_recent(self, since: dt.datetime | None = None, max_results: int = 25) -> List[Dict[str, Any]]:
        headers = {"Authorization": f"Bearer {self.bearer}"}
        url = f"{self.base}/users/{self.user_id}/tweets"
        params = {
            "max_results": str(max_results if 5 <= max_results <= 100 else 50),
            "tweet.fields": "created_at,entities",
            "exclude": "replies,retweets",
        }
        r = requests.get(url, headers=headers, params=params, timeout=30)
        if r.status_code == 401:
            return []
        r.raise_for_status()
        data = r.json()
        items: List[Dict[str, Any]] = []
        for t in data.get("data", []):
            ts = dt.datetime.fromisoformat(t["created_at"].replace("Z","+00:00"))
            if since and ts <= since:
                continue
            text = t.get("text","")
            tid = t.get("id","")
            items.append({
                "external_id": tid,
                "permalink": f"https://x.com/i/web/status/{tid}",
                "title": text[:80],
                "caption": text,
                "media_url": "",
                "media_type": "post",
                "published_at": ts,
            })
        return items
