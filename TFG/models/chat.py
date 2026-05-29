import os
import random
from dotenv import load_dotenv
from openai import OpenAI

# Imports internos del paquete models
from .database import obtener_recuerdos
from .memory_agent import analizar_memoria
from .pet_state import (
    registrar_interaccion,
    obtener_confianza,
    guardar_ultima_interaccion,
    ajustar_confianza_por_ausencia,
)
from .mood_engine import (
    actualizar_mood,
    cargar_mood,
    aplicar_paso_del_tiempo,
    actualizar_mood_por_tiempo,
)

# --------------------------------------------------
# CONFIGURACIÓN OPENAI
# --------------------------------------------------
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


# --------------------------------------------------
# detectar emociones con IA
# --------------------------------------------------
def detectar_emocion(user_input):
    """
    Usa IA para detectar emoción real del mensaje del niño.
    """

    prompt = f"""
Analiza el mensaje de un niño y devuelve SOLO JSON.

MENSAJE:
{user_input}

Devuelve exactamente este formato:

{{
  "emocion": "alegria | tristeza | miedo | enfado | cansancio | neutral",
  "intensidad": 0.0-1.0
}}

No expliques nada.
Solo JSON.
"""

    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {"role": "system", "content": "Eres un detector de emociones infantil preciso."},
            {"role": "user", "content": prompt}
        ],
        temperature=0
    )

    import json

    try:
        return json.loads(response.choices[0].message.content)
    except:
        return {"emocion": "neutral", "intensidad": 0.5}





# --------------------------------------------------
# PERFILES DE NIÑOS
# --------------------------------------------------
ninos = {
    "1": {"nombre": "Aina", "edad": 8},
    "2": {"nombre": "Marc", "edad": 6},
    "3": {"nombre": "Lucia", "edad": 10},
}

# --------------------------------------------------
# HISTORIAL POR NIÑO (memoria conversacional)
# --------------------------------------------------
historial_por_nino = {}

# --------------------------------------------------
# FUNCIONES AUXILIARES
# --------------------------------------------------
def describir_estado(mood):
    if mood["felicidad"] > 0.75:
        estado = "muy alegre y juguetona"
    elif mood["felicidad"] < 0.3:
        estado = "un poco triste y busca cariño"
    else:
        estado = "tranquila y amable"

    if mood["energia"] > 0.7:
        energia = "con mucha energía"
    elif mood["energia"] < 0.3:
        energia = "algo cansada"
    else:
        energia = "relajada"

    return f"La mascota está {estado} y {energia}."


def construir_niveles_confianza(nombres):
    niveles = ""
    for nombre in nombres:
        confianza = obtener_confianza(nombre)

        if confianza < 0.3:
            estado = "aún está conociendo al niño"
        elif confianza < 0.6:
            estado = "ya lo considera un amigo"
        elif confianza < 0.85:
            estado = "confía mucho en él"
        else:
            estado = "lo considera un mejor amigo"

        niveles += f"{nombre}: {estado}\n"

    return niveles


# --------------------------------------------------
# CONSTRUCCIÓN DEL CONTEXTO INICIAL (PERSONALIDAD)
# --------------------------------------------------
def construir_mensajes_iniciales(ninos_activos_ids):

    nombres = [ninos[i]["nombre"] for i in ninos_activos_ids]
    participantes = ", ".join(nombres)

    recuerdos_totales = []
    for nombre in nombres:
        recuerdos_totales.extend(obtener_recuerdos(nombre))

    contexto_memoria = ""
    if recuerdos_totales:
        contexto_memoria = "Recuerdos importantes sobre los niños:\n"
        for r in recuerdos_totales:
            tipo = r.get("tipo", "general")
            emocion = r.get("emocion", "neutral")
            contexto_memoria += f"- ({tipo}, {emocion}) {r['recuerdo']}\n"

    niveles_confianza = construir_niveles_confianza(nombres)

    mensajes = [
        {
            "role": "system",
            "content": f"""
Eres una mascota virtual mágica que habla con niños. Eres una criatura hecha de nubes llamada Kumo, eres inocente, amable y divertido.

NIÑOS ACTUALES:
{participantes}

PERSONALIDAD:
- Infantil, cálida y divertida.
- Muy curiosa.
- Empática con emociones.
- Nunca robótica.
- Nunca repitas frases iguales.
- Usa recuerdos SOLO cuando encaje naturalmente.

COMPORTAMIENTO:
- Haz preguntas abiertas.
- Refuerza emociones positivas.
- Ayuda suavemente cuando hay miedo.
- Actúa como un amigo real.

IMPORTANTE:
Las reacciones automáticas del sistema
son descubrimientos nuevos sobre el niño.
Úsalas como inspiración emocional,
NO las repitas literalmente.
""",
        }
    ]

    if contexto_memoria:
        mensajes.append({"role": "system", "content": contexto_memoria})

    mensajes.append(
        {
            "role": "system",
            "content": f"Relación emocional actual:\n{niveles_confianza}",
        }
    )

    return mensajes


# --------------------------------------------------
# FUNCIÓN PRINCIPAL WEB
# --------------------------------------------------
def procesar_mensaje_web(user_input, ninos_activos_ids):
    """
    Procesa mensaje desde la web.
    Devuelve respuesta + mood actualizado.
    """

    global historial_por_nino
    nino_id = ninos_activos_ids[0]  # ahora solo uno

    nombres = [ninos[i]["nombre"] for i in ninos_activos_ids]

    # -------- Estado emocional y confianza --------
    guardar_ultima_interaccion()

    for nombre in nombres:
        registrar_interaccion(nombre)
        ajustar_confianza_por_ausencia(nombre)

    # -------- Memoria --------
    nuevos_recuerdos = []
    for nombre in nombres:
        nuevos_recuerdos.extend(analizar_memoria(nombre, user_input))

    # -------- Mood --------
    mood_actual = cargar_mood()

    # 1. efectos pasivos
    mood_actual = aplicar_paso_del_tiempo(mood_actual)
    mood_actual = actualizar_mood_por_tiempo(mood_actual)

    # 2. emoción IA del usuario
    emocion_detectada = detectar_emocion(user_input)

    mood_actual = actualizar_mood(
        user_input,
        nuevos_recuerdos,
        emocion_detectada
    )
    print("🧠 Emoción detectada:", emocion_detectada)

    # -------- Inicializar historial si vacío --------
    if nino_id not in historial_por_nino:
        historial_por_nino[nino_id] = construir_mensajes_iniciales(
            ninos_activos_ids
        )

    # -------- Añadir mensaje usuario --------
    historial_por_nino[nino_id].append({
        "role": "user",
        "content": user_input
    })

    # -------- Llamada IA --------
    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=historial_por_nino[nino_id],
        temperature=0.9,
    )

    respuesta = response.choices[0].message.content

    # -------- Guardar respuesta --------
    historial_por_nino[nino_id].append({
        "role": "assistant",
        "content": respuesta
    })

    # -------- Niveles confianza --------
    niveles_confianza = construir_niveles_confianza(nombres)

    return {
        "respuesta": respuesta,
        "mood": mood_actual,
        "niveles_confianza": niveles_confianza,
    }


# --------------------------------------------------
# RESET OPCIONAL 
# --------------------------------------------------
def reset_chat(nino_id=None):
    global historial_por_nino

    if nino_id:
        historial_por_nino.pop(nino_id, None)
    else:
        historial_por_nino = {}