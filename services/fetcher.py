
# services/fetcher.py
import feedparser
import requests
from bs4 import BeautifulSoup
from datetime import datetime
from models import db
from services.ai_service import summarize_text

USER_AGENT = "MiRecoleccionBot/1.0 (+https://tusitio.example)"

def extract_text_from_url(url: str) -> str:
    try:
        headers = {"User-Agent": USER_AGENT}
        r = requests.get(url, headers=headers, timeout=10)
        r.raise_for_status()
        soup = BeautifulSoup(r.text, "html.parser")
        article = soup.find("article")
        if article:
            return article.get_text(separator="\n").strip()
        for s in soup(["script", "style", "noscript"]):
            s.decompose()
        text = soup.get_text(separator="\n")
        return " ".join([line.strip() for line in text.splitlines() if line.strip()])[:120000]
    except Exception:
        return ""

def process_feed_entry(source, entry):
    url = entry.get("link") or entry.get("id")
    if not url:
        return None
    if db.article_exists(url):
        return None
    title = entry.get("title", "")[:1000]
    content = ""
    if "content" in entry and entry.content:
        content = entry.content[0].value
    elif entry.get("summary"):
        content = entry.get("summary")
    else:
        content = extract_text_from_url(url)
    published = None
    try:
        if entry.get("published_parsed"):
            published = datetime(*entry.published_parsed[:6])
    except Exception:
        published = None
    summary = summarize_text(content)
    art = db.add_article(source.id, title, url, content, summary, published)
    return art

def collect_from_source(source):
    fp = feedparser.parse(source.url)
    if fp.bozo == 0 and fp.entries:
        results = []
        for entry in fp.entries[:20]:
            art = process_feed_entry(source, entry)
            if art:
                results.append(art)
        return results
    else:
        text = extract_text_from_url(source.url)
        if not text:
            return []
        summary = summarize_text(text)
        art = db.add_article(source.id, f"Contenido de {source.name or source.url}", source.url, text, summary)
        return [art] if art else []

def collect_all_sources():
    sources = db.get_sources()
    collected = 0
    for s in sources:
        try:
            arts = collect_from_source(s)
            collected += len(arts or [])
        except Exception:
            continue
    return collected
