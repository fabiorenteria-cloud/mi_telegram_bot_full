
# controllers/handlers.py
import os
import asyncio
from telegram import Update
from telegram.ext import ContextTypes, CommandHandler
from models import db
from services import fetcher

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "Hola 👋\n"
        "Soy un bot que recolecta información pública (RSS/páginas) y usa IA para resumir.\n\n"
        "Comandos:\n"
        "/addsource <url> [nombre] - Añadir una fuente (RSS o web)\n"
        "/listsources - Listar fuentes\n"
        "/collectnow - Ejecutar recolección ahora\n"
        "/recent - Mostrar artículos recientes\n"
    )
    await update.message.reply_text(text)

async def addsource(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Uso: /addsource <url> [nombre]")
        return
    url = context.args[0]
    name = " ".join(context.args[1:]) if len(context.args) > 1 else url
    src = await asyncio.to_thread(db.add_source, name, url)
    await update.message.reply_text(f"Fuente añadida: {src.name} ({src.url})")

async def listsources(update: Update, context: ContextTypes.DEFAULT_TYPE):
    sources = await asyncio.to_thread(db.get_sources)
    if not sources:
        await update.message.reply_text("No hay fuentes registradas.")
        return
    text = "\n".join([f"{s.id}. {s.name} — {s.url}" for s in sources])
    await update.message.reply_text(text)

async def collectnow(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = await update.message.reply_text("Iniciando recolección... esto puede tardar unos segundos.")
    count = await asyncio.to_thread(fetcher.collect_all_sources)
    await msg.edit_text(f"Recolección completada. Artículos nuevos añadidos: {count}")

async def recent(update: Update, context: ContextTypes.DEFAULT_TYPE):
    arts = await asyncio.to_thread(db.get_recent_articles, 10)
    if not arts:
        await update.message.reply_text("No hay artículos aún.")
        return
    msgs = []
    for a in arts:
        line = f"• {a.title[:120]}\n  {a.summary[:300]}\n  {a.url}\n"
        msgs.append(line)
    for chunk in split_messages("\n\n".join(msgs)):
        await update.message.reply_text(chunk)

def split_messages(s: str, max_len=3500):
    chunks = []
    while s:
        chunks.append(s[:max_len])
        s = s[max_len:]
    return chunks

async def scheduled_collect(context: ContextTypes.DEFAULT_TYPE):
    count = await context.application.run_in_thread(fetcher.collect_all_sources)
    admin_id = os.getenv("ADMIN_CHAT_ID")
    if admin_id:
        try:
            await context.bot.send_message(chat_id=int(admin_id), text=f"Recolección automática: {count} artículos nuevos.")
        except Exception:
            pass

handlers = [
    CommandHandler("start", start),
    CommandHandler("addsource", addsource),
    CommandHandler("listsources", listsources),
    CommandHandler("collectnow", collectnow),
    CommandHandler("recent", recent),
]
