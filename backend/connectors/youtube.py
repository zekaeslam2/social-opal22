
from __future__ import annotations
import requests, datetime as dt, isodate
from typing import List, Dict, Any

class YouTubeConnector:
    def __init__(self, api_key: str, channel_id: str):
        self.api_key = api_key
        self.channel_id = channel_id
        self.base = "https://www.googleapis.com/youtube/v3"

    def _get_uploads_playlist_id(self) -> str:
        url = f"{self.base}/channels"
        params = {"part":"contentDetails","id":self.channel_id,"key":self.api_key}
        r = requests.get(url, params=params, timeout=30)
        r.raise_for_status()
        items = r.json().get("items", [])
        if not items:
            return ""
        return items[0]["contentDetails"]["relatedPlaylists"]["uploads"]

    def _get_durations(self, video_ids: List[str]) -> Dict[str, int]:
        if not video_ids:
            return {}
        url = f"{self.base}/videos"
        params = {"part":"contentDetails","id":",".join(video_ids),"key":self.api_key}
        r = requests.get(url, params=params, timeout=30)
        r.raise_for_status()
        data = r.json()
        out: Dict[str, int] = {}
        for it in data.get("items", []):
            vid = it["id"]
            dur_iso = it["contentDetails"]["duration"]  # e.g., "PT45S"
            try:
                seconds = int(isodate.parse_duration(dur_iso).total_seconds())
            except Exception:
                seconds = 0
            out[vid] = seconds
        return out

    def fetch_recent(self, since: dt.datetime | None = None, max_results: int = 50) -> List[Dict[str, Any]]:
        uploads = self._get_uploads_playlist_id()
        if not uploads:
            return []
        url = f"{self.base}/playlistItems"
        params = {"part":"snippet,contentDetails","playlistId":uploads,"maxResults":50,"key":self.api_key}
        items: List[Dict[str, Any]] = []
        nextPageToken = None
        while True:
            p = dict(params)
            if nextPageToken:
                p["pageToken"] = nextPageToken
            r = requests.get(url, params=p, timeout=30)
            r.raise_for_status()
            data = r.json()
            batch_video_ids = []
            batch_snippets = {}
            for it in data.get("items", []):
                sn = it["snippet"]
                published_at = dt.datetime.fromisoformat(sn["publishedAt"].replace("Z","+00:00"))
                if since and published_at <= since:
                    continue
                video_id = it["contentDetails"]["videoId"]
                batch_video_ids.append(video_id)
                batch_snippets[video_id] = sn
            durations = self._get_durations(batch_video_ids)
            for vid in batch_video_ids:
                secs = durations.get(vid, 0)
                if secs <= 0 or secs > 60:
                    continue  # احتفظ فقط بالـ Shorts (<= 60 ثانية)
                sn = batch_snippets[vid]
                published_at = dt.datetime.fromisoformat(sn["publishedAt"].replace("Z","+00:00"))
                items.append({
                    "external_id": vid,
                    "permalink": f"https://www.youtube.com/shorts/{vid}",
                    "title": sn.get("title","")[:250],
                    "caption": sn.get("description","") or "",
                    "media_url": f"https://img.youtube.com/vi/{vid}/hqdefault.jpg",
                    "media_type": "video",
                    "published_at": published_at,
                })
            nextPageToken = data.get("nextPageToken")
            if not nextPageToken:
                break
        return items
