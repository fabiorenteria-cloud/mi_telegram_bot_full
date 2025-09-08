
# models/db.py
import os
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, UniqueConstraint
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./data.db")
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()

class Source(Base):
    __tablename__ = "sources"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(256))
    url = Column(String(1000), unique=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class Article(Base):
    __tablename__ = "articles"
    id = Column(Integer, primary_key=True, index=True)
    source_id = Column(Integer, index=True)
    title = Column(String(1000))
    url = Column(String(1500), unique=True, index=True)
    content = Column(Text)
    summary = Column(Text)
    published = Column(DateTime, nullable=True)
    collected_at = Column(DateTime, default=datetime.utcnow)
    __table_args__ = (UniqueConstraint('url', name='_article_url_uc'),)

def init_db():
    Base.metadata.create_all(bind=engine)

def add_source(name: str, url: str):
    session = SessionLocal()
    try:
        src = session.query(Source).filter_by(url=url).first()
        if src:
            return src
        src = Source(name=name, url=url)
        session.add(src)
        session.commit()
        session.refresh(src)
        return src
    finally:
        session.close()

def get_sources():
    session = SessionLocal()
    try:
        return session.query(Source).all()
    finally:
        session.close()

def article_exists(url: str) -> bool:
    session = SessionLocal()
    try:
        return session.query(Article).filter_by(url=url).first() is not None
    finally:
        session.close()

def add_article(source_id: int, title: str, url: str, content: str, summary: str, published: datetime = None):
    session = SessionLocal()
    try:
        if session.query(Article).filter_by(url=url).first():
            return None
        art = Article(
            source_id=source_id,
            title=title[:1000] if title else None,
            url=url,
            content=content,
            summary=summary,
            published=published
        )
        session.add(art)
        session.commit()
        session.refresh(art)
        return art
    finally:
        session.close()

def get_recent_articles(limit=20):
    session = SessionLocal()
    try:
        return session.query(Article).order_by(Article.collected_at.desc()).limit(limit).all()
    finally:
        session.close()

