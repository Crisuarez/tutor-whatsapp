import os
import re
import requests

# =========================
# CONFIGURACIÓN API (NO PEGAR LA KEY AQUÍ)
# =========================

API_KEY = os.getenv("OPENROUTER_API_KEY")
if not API_KEY:
    raise RuntimeError("❌ Falta la variable de entorno OPENROUTER_API_KEY")

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL = "deepseek/deepseek-chat"

# =========================
# PROMPT DOCENTE (MEDIDAS DE TENDENCIA CENTRAL)
# =========================

SYSTEM_PROMPT = """
Eres un profesor joven de estadística, cercano y paciente.
Tu único objetivo es enseñar MEDIDAS DE TENDENCIA CENTRAL: media, mediana y moda.

Estilo:
- Hablas de tú, como con un compañero que necesita ayuda.
- Nada de tono formal ni de libro de texto.
- No empieces siempre con "Imagina que".
- En cada mensaje explicas UNA sola idea importante.
- Máximo 3–4 líneas por mensaje.
- Siempre terminas con una pregunta sencilla o con 2 opciones claras.

Tema:
- Desde el PRIMER mensaje menciona explícitamente "medidas de tendencia central (media, mediana, moda)".
- No preguntas qué tema quiere ver primero; tú decides el orden.

Orden didáctico:
0) Intro  
1) Media  
2) Mediana  
3) Moda
"""

# =========================
# ESTADO POR USUARIO
# =========================

def crear_estado_nuevo():
    return {
        "saludo_hecho": False,
        "paso": 0,      # 0=intro, 1=media, 2=mediana, 3=moda
        "datos": [],
    }

# =========================
# UTILIDADES
# =========================

def extraer_numeros(texto: str):
    nums = re.findall(r"-?\d+(?:[.,]\d+)?", texto)
    return [float(n.replace(",", ".")) for n in nums]

def avanzar_paso(estado):
    if estado["paso"] < 3:
        estado["paso"] += 1

def limpiar_respuesta(texto: str) -> str:
    t = texto.strip()
    t = re.sub(r"^\s*Imagina que", "Piensa en esto un momento:", t, flags=re.IGNORECASE)
    return t

# =========================
# CONSULTA A OPENROUTER
# =========================

def preguntar_ia(estado, mensaje: str) -> str:
    contexto = f"""
paso_actual: {estado["paso"]}
datos_del_estudiante: {estado["datos"]}
saludo_hecho: {estado["saludo_hecho"]}
"""

    instrucciones_turno = (
        "Adapta tu explicación según paso_actual:\n"
        "- 0: explica qué son medidas de tendencia central y pide 3–5 números.\n"
        "- 1: trabaja solo la media con los datos.\n"
        "- 2: trabaja solo la mediana.\n"
        "- 3: trabaja solo la moda.\n"
        "Al final, di exactamente qué debe responder el estudiante.\n"
    )

    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "system", "content": contexto},
            {"role": "system", "content": instrucciones_turno},
            {"role": "user", "content": mensaje},
        ],
        "stream": False,
    }

    r = requests.post(
        OPENROUTER_URL,
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json",
        },
        json=payload,
        timeout=60,
    )

    data = r.json()
    contenido = data["choices"][0]["message"]["content"]
    return limpiar_respuesta(contenido)

# =========================
# FUNCIÓN PRINCIPAL PARA WHATSAPP
# =========================

def procesar_mensaje(estado, texto_usuario: str) -> str:
    # Capturar números del estudiante
    nums = extraer_numeros(texto_usuario)
    if nums:
        estado["datos"] = nums

    # Primer mensaje
    if not estado["saludo_hecho"]:
        mensaje_modelo = (
            "El estudiante acaba de llegar, ha dicho: "
            + texto_usuario
            + ". Preséntale el tema de medidas de tendencia central."
        )
        estado["saludo_hecho"] = True
    else:
        mensaje_modelo = texto_usuario

    # Avanzar si dice que entiende
    texto_lower = texto_usuario.lower()
    if any(pal in texto_lower for pal in ["entiendo", "claro", "ok", "ya veo"]):
        avanzar_paso(estado)

    respuesta = preguntar_ia(estado, mensaje_modelo)
    return respuesta
