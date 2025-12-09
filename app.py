import os
import requests
from flask import Flask, request

from tutor_core import crear_estado_nuevo, procesar_mensaje

app = Flask(__name__)

TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
if not TELEGRAM_TOKEN:
    raise RuntimeError("Falta TELEGRAM_BOT_TOKEN")

TELEGRAM_API_URL = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}"

# Estado por usuario (chat_id)
estados_por_usuario = {}

@app.route("/telegram", methods=["POST"])
def telegram_webhook():
    data = request.get_json()

    if "message" not in data:
        return "ok"

    chat_id = data["message"]["chat"]["id"]
    texto = data["message"].get("text", "")

    estado = estados_por_usuario.get(chat_id)
    if estado is None:
        estado = crear_estado_nuevo()
        estados_por_usuario[chat_id] = estado

    respuesta_texto = procesar_mensaje(estado, texto)

    enviar_mensaje(chat_id, respuesta_texto)
    return "ok"

def enviar_mensaje(chat_id, texto):
    url = f"{TELEGRAM_API_URL}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": texto
    }
    requests.post(url, json=payload)

@app.route("/", methods=["GET"])
def health():
    return "Tutor de medidas de tendencia central en Telegram OK"

if __name__ == "__main__":
    app.run()
