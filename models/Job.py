
# controllers/jobs.py
import os
import logging
import requests

logger = logging.getLogger(__name__)

NEWS_API_KEY = os.getenv("NEWS_API_KEY")

async def fetch_news(context):
    """
    Función que consulta noticias de una API pública
    y envía un resumen al chat definido.
    """
    chat_id = context.job.data.get("chat_id")

    if not chat_id:
        logger.warning("No se configuró CHAT_ID en el .env, no se puede enviar mensaje.")
        return

    if not NEWS_API_KEY:
        logger.warning("No se configuró NEWS_API_KEY en el .env, no se pueden traer noticias.")
        return

    try:
        # Consultar noticias (ejemplo: titulares de tecnología en español)
        url = (
            f"https://newsapi.org/v2/top-headlines?"
            f"category=technology&language=es&apiKey={NEWS_API_KEY}"
        )
        response = requests.get(url)
        data = response.json()

        if data.get("status") != "ok":
            logger.error(f"Error al traer noticias: {data}")
            return

        articles = data.get("articles", [])[:3]  # solo las 3 primeras noticias

        if not articles:
            await context.bot.send_message(chat_id=chat_id, text="⚠️ No se encontraron noticias.")
            return

        # Construir mensaje
        mensaje = "📰 Noticias tecnológicas destacadas:\n\n"
        for art in articles:
            titulo = art.get("title", "Sin título")
            fuente = art.get("source", {}).get("name", "Desconocido")
            url_noticia = art.get("url", "#")
            mensaje += f"🔹 <b>{titulo}</b>\n({fuente})\n{url_noticia}\n\n"

        # Enviar al chat en formato HTML
        await context.bot.send_message(chat_id=chat_id, text=mensaje, parse_mode="HTML")

        logger.info(f"Noticias enviadas al chat {chat_id}")

    except Exception as e:
        logger.error(f"Error en fetch_news: {e}")
