
from sqlalchemy import create_engine, Integer, String, DateTime, Text, ForeignKey, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker

from dotenv import load_dotenv
import os

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./social_monitor.db")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {},
    pool_pre_ping=True,
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

class Base(DeclarativeBase):
    pass

class PlatformAccount(Base):
    __tablename__ = "platform_accounts"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    platform: Mapped[str] = mapped_column(String(32), index=True)  # instagram, youtube, tiktok, x
    name: Mapped[str] = mapped_column(String(128), default="")
    # credentials (مخزنة نصيًا لأجل البساطة - يفضل لاحقًا تشفيرها/استخدام خزنة أسرار)
    credentials_json: Mapped[str] = mapped_column(Text, default="{}")
    created_at: Mapped["datetime"] = mapped_column(DateTime, server_default=func.now())
    posts = relationship("Post", back_populates="account")

class Post(Base):
    __tablename__ = "posts"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("platform_accounts.id"), index=True)
    platform: Mapped[str] = mapped_column(String(32), index=True)
    external_id: Mapped[str] = mapped_column(String(128), index=True)  # id من المنصة
    permalink: Mapped[str] = mapped_column(String(512), default="")
    title: Mapped[str] = mapped_column(String(512), default="")
    caption: Mapped[str] = mapped_column(Text, default="")
    media_url: Mapped[str] = mapped_column(String(1024), default="")
    media_type: Mapped[str] = mapped_column(String(64), default="")  # image, video, etc.
    published_at: Mapped["datetime"] = mapped_column(DateTime, index=True)
    fetched_at: Mapped["datetime"] = mapped_column(DateTime, server_default=func.now())

    account = relationship("PlatformAccount", back_populates="posts")

def init_db():
    Base.metadata.create_all(bind=engine)
