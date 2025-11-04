import os

os.environ["DISCORD_NO_VOICE"] = "1"

# === ОСТАЛЬНЫЕ ИМПОРТЫ ===
import asyncio
import logging
import socket
from threading import Thread
from flask import Flask

from src.core.bot import NaeratusBot
from src.core.config import settings
from src.database.connection import init_db
from src.database.discipline import init_discipline_db
from src.database.economy import init_economy_db

# === ВЕБ-СЕРВЕР ДЛЯ UPTIMEROBOT ===
app = Flask(__name__)


@app.route('/')
def health_check():
    return "Бот жив! 💚"


@app.route('/ping')
def ping():
    return "pong", 200


def run_flask():
    try:
        app.run(host='0.0.0.0', port=8080, debug=False, use_reloader=False)
    except Exception as e:
        logging.error(f"❌ Ошибка Flask-сервера: {e}")


def is_port_open(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(('0.0.0.0', port)) == 0


# === ОСНОВНОЙ ЗАПУСК ===
async def main():
    logging.basicConfig(
        level=logging.INFO,
        format="[%(asctime)s] [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    logging.info("🚀 Запуск бота...")

    init_db()
    init_discipline_db()
    init_economy_db()

    # Запускаем веб-сервер в фоне
    flask_thread = Thread(target=run_flask, daemon=True)
    flask_thread.start()

    # Ждём немного, чтобы сервер успел стартовать
    await asyncio.sleep(1)

    if is_port_open(8080):
        logging.info("✅ Порт 8080 открыт — сервер работает!")
    else:
        logging.warning(
            "⚠️ Порт 8080 НЕ открыт! Replit может не показать URL.")

    logging.info("🌐 Сервер запущен для UptimeRobot (проверь Open in Browser)")

    bot = NaeratusBot()
    try:
        await bot.start(settings.TOKEN)
    except KeyboardInterrupt:
        logging.warning("🛑 Бот остановлен вручную.")
        await bot.close()


if __name__ == "__main__":
    asyncio.run(main())
