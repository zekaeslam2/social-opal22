
from fastapi import FastAPI, Request, Form, Depends
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from apscheduler.schedulers.background import BackgroundScheduler
from dotenv import load_dotenv
import os, json, datetime as dt

from database import init_db, SessionLocal, PlatformAccount, Post
from fetcher import fetch_all

load_dotenv()
init_db()

app = FastAPI(title="Social Monitor", version="0.1.0")
app.mount("/static", StaticFiles(directory="backend/static"), name="static")
templates = Jinja2Templates(directory="backend/templates")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Scheduler to fetch periodically
scheduler = BackgroundScheduler(daemon=True)
scheduler.add_job(fetch_all, "interval", minutes=15, id="fetch_job", replace_existing=True)
scheduler.start()

@app.get("/", response_class=HTMLResponse)
def index(request: Request, db: Session = Depends(get_db), platform: str | None = None, date_filter: str | None = None):
    q = db.query(Post)
    if platform:
        q = q.filter(Post.platform == platform)
    # date filters
    now = dt.datetime.now(dt.timezone.utc)
    if date_filter == "today":
        start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        q = q.filter(Post.published_at >= start)
    elif date_filter == "last7":
        start = now - dt.timedelta(days=7)
        q = q.filter(Post.published_at >= start)
    elif date_filter == "month":
        start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        q = q.filter(Post.published_at >= start)
    posts = q.order_by(Post.published_at.desc()).limit(200).all()
    platforms = ["instagram","youtube","tiktok","x"]
    return templates.TemplateResponse("index.html", {"request": request, "posts": posts, "platforms": platforms, "active_platform": platform or "", "date_filter": date_filter or ""})

@app.get("/settings", response_class=HTMLResponse)
def settings_page(request: Request, db: Session = Depends(get_db)):
    accounts = db.query(PlatformAccount).order_by(PlatformAccount.platform).all()
    return templates.TemplateResponse("settings.html", {"request": request, "accounts": accounts})

@app.post("/settings/add")
def add_account(platform: str = Form(...), name: str = Form(""), credentials_json: str = Form("{}"), db: Session = Depends(get_db)):
    try:
        json.loads(credentials_json or "{}")
    except Exception:
        return JSONResponse({"ok": False, "error": "الرجاء إدخال JSON صحيح في بيانات الاعتماد."}, status_code=400)
    acc = PlatformAccount(platform=platform, name=name, credentials_json=credentials_json or "{}")
    db.add(acc)
    db.commit()
    return RedirectResponse(url="/settings", status_code=302)

@app.post("/settings/delete")
def delete_account(account_id: int = Form(...), db: Session = Depends(get_db)):
    acc = db.query(PlatformAccount).get(account_id)
    if acc:
        db.delete(acc)
        db.commit()
    return RedirectResponse(url="/settings", status_code=302)

@app.get("/fetch-now")
def fetch_now():
    total = fetch_all()
    return JSONResponse({"ok": True, "new_posts": total})

@app.get("/posts")
def list_posts(limit: int = 100, db: Session = Depends(get_db)):
    posts = db.query(Post).order_by(Post.published_at.desc()).limit(limit).all()
    def to_dict(p: Post):
        return {
            "id": p.id,
            "platform": p.platform,
            "permalink": p.permalink,
            "title": p.title,
            "caption": p.caption,
            "media_url": p.media_url,
            "published_at": p.published_at.isoformat() if p.published_at else None,
        }
    return {"items": [to_dict(p) for p in posts]}
