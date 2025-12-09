# app.py
from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
from tutor_core import crear_estado_nuevo, procesar_mensaje

app = Flask(__name__)

estados_por_usuario = {}  # clave: número de WhatsApp

@app.route("/whatsapp", methods=["POST"])
def whatsapp_webhook():
    from_number = request.values.get("From", "")
    body = request.values.get("Body", "").strip()

    estado = estados_por_usuario.get(from_number)
    if estado is None:
        estado = crear_estado_nuevo()
        estados_por_usuario[from_number] = estado

    respuesta_texto = procesar_mensaje(estado, body)

    resp = MessagingResponse()
    msg = resp.message()
    msg.body(respuesta_texto)

    return str(resp)

@app.route("/", methods=["GET"])
def health():
    return "Tutor de medidas de tendencia central OK"

if __name__ == "__main__":
    app.run()
