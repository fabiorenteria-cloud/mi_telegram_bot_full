# Mi Telegram Bot con IA

Este proyecto implementa un bot de Telegram en Python que recolecta información de fuentes públicas (RSS o páginas web), la almacena en una base de datos SQLite y usa un modelo de IA (OpenAI) para generar resúmenes.

## Estructura

```
mi_telegram_bot/
├─ controllers/
│  └─ handlers.py
├─ models/
│  └─ db.py
├─ services/
│  ├─ fetcher.py
│  └─ ai_service.py
├─ main.py
├─ requirements.txt
├─ .env.example
└─ README.md
```

## Instalación

```bash
python -m venv venv
source venv/bin/activate  # En Linux/Mac
venv\Scripts\activate   # En Windows

pip install -r requirements.txt
```

## Configuración

1. Copia `.env.example` a `.env` y añade tus credenciales.
2. Ejecuta el bot:
   ```bash
   python main.py
   ```
