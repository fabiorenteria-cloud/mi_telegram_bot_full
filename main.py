
# main.py
import os
import logging
from dotenv import load_dotenv
from telegram.ext import ApplicationBuilder
from models import db
from controllers import handlers
from controllers.jobs import fetch_news

# Cargar variables de entorno
load_dotenv()
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
FETCH_INTERVAL = int(os.getenv("FETCH_INTERVAL", 60))
CHAT_ID = int(os.getenv("CHAT_ID", 0))  # ID del chat

# Configuración de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def main():
    # Inicializar la base de datos
    db.init_db()

    if not TELEGRAM_TOKEN:
        raise RuntimeError("TELEGRAM_TOKEN no está definido en el archivo .env")

    # Crear aplicación de Telegram
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

    # Registrar handlers
    for h in handlers.handlers:
        app.add_handler(h)

    # Ejecutar tarea periódica para traer noticias
    app.job_queue.run_repeating(
        fetch_news,
        interval=FETCH_INTERVAL,
        first=10,
        data={"chat_id": CHAT_ID}  # pasamos el chat_id
    )

    logger.info("Bot iniciado. Esperando mensajes...")
    app.run_polling()

if __name__ == "__main__":
    main()
