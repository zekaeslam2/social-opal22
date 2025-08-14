
from __future__ import annotations
import json, datetime as dt
from sqlalchemy.orm import Session
from database import SessionLocal, Post, PlatformAccount
from connectors.instagram import InstagramConnector
from connectors.youtube import YouTubeConnector
from connectors.tiktok import TikTokConnector
from connectors.x_twitter import XConnector

def _get_last_timestamp(db: Session, platform: str, account_id: int):
    q = db.query(Post).filter(Post.platform == platform, Post.account_id == account_id).order_by(Post.published_at.desc()).first()
    return q.published_at if q else None

def fetch_all():
    db = SessionLocal()
    try:
        accounts = db.query(PlatformAccount).all()
        total_new = 0
        for acc in accounts:
            creds = json.loads(acc.credentials_json or "{}")
            since = _get_last_timestamp(db, acc.platform, acc.id)
            fetched = []
            if acc.platform == "instagram":
                conn = InstagramConnector(access_token=creds.get("access_token",""), ig_user_id=creds.get("ig_user_id",""))
                fetched = conn.fetch_recent(since=since)
            elif acc.platform == "youtube":
                conn = YouTubeConnector(api_key=creds.get("api_key",""), channel_id=creds.get("channel_id",""))
                fetched = conn.fetch_recent(since=since)
            elif acc.platform == "tiktok":
                conn = TikTokConnector(access_token=creds.get("access_token",""), base_url=creds.get("base_url","https://open-api.tiktok.com"))
                fetched = conn.fetch_recent(since=since)
            elif acc.platform == "x":
                conn = XConnector(bearer_token=creds.get("bearer_token",""), user_id=creds.get("user_id",""))
                fetched = conn.fetch_recent(since=since)
            for it in fetched:
                post = Post(
                    account_id=acc.id,
                    platform=acc.platform,
                    external_id=it["external_id"],
                    permalink=it["permalink"],
                    title=it.get("title",""),
                    caption=it.get("caption",""),
                    media_url=it.get("media_url",""),
                    media_type=it.get("media_type",""),
                    published_at=it["published_at"],
                )
                db.add(post)
            if fetched:
                total_new += len(fetched)
        db.commit()
        return total_new
    finally:
        db.close()
