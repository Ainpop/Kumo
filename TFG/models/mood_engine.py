import json
import os
import time
from .pet_state import cargar_ultima_interaccion

# -----------------------
# Constantes y archivos
# -----------------------
MOOD_FILE = "mood_state.json"

# -----------------------
# Estado inicial
# -----------------------
def mood_inicial():
    return {
        "felicidad": 0.6,
        "energia": 0.6,
        "confianza": 0.3,
        "cansancio": 0.2
    }

# -----------------------
# Clamp
# -----------------------
def clamp(valor):
    return max(0.0, min(1.0, valor))

# -----------------------
# Cargar mood
# -----------------------
def cargar_mood():
    if not os.path.exists(MOOD_FILE):
        guardar_mood(mood_inicial())
        return mood_inicial()
    try:
        with open(MOOD_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return mood_inicial()

# -----------------------
# Guardar mood
# -----------------------
def guardar_mood(mood):
    with open(MOOD_FILE, "w", encoding="utf-8") as f:
        json.dump(mood, f, indent=2, ensure_ascii=False)

# -----------------------
# ACTUALIZAR MOOD
# -----------------------
def actualizar_mood(mensaje, recuerdos_nuevos, emocion_detectada=None):
    mood = cargar_mood()

    # interacción base
    mood["confianza"] += 0.02
    mood["cansancio"] += 0.01

    # -------------------------
    # EMOCIÓN DETECTADA POR IA
    # -------------------------
    if emocion_detectada:
        emocion = emocion_detectada.get("emocion", "neutral")
        intensidad = emocion_detectada.get("intensidad", 0.5)

        if emocion == "tristeza":
            mood["felicidad"] -= 0.25 * intensidad
            mood["energia"] -= 0.1 * intensidad

        elif emocion == "miedo":
            mood["felicidad"] -= 0.2 * intensidad
            mood["confianza"] += 0.05

        elif emocion == "enfado":
            mood["confianza"] -= 0.05
            mood["felicidad"] -= 0.15 * intensidad

        elif emocion == "cansancio":
            mood["energia"] -= 0.25 * intensidad

        elif emocion == "alegria":
            mood["felicidad"] += 0.2 * intensidad
            mood["energia"] += 0.1 * intensidad

    # -------------------------
    # recuerdos
    # -------------------------
    for r in recuerdos_nuevos:
        tipo = r.get("tipo")

        if tipo == "hobby":
            mood["energia"] += 0.05
        elif tipo == "emoción":
            mood["confianza"] += 0.05
        elif tipo == "miedo":
            mood["felicidad"] -= 0.1
            mood["confianza"] += 0.04

    # clamp
    for k in mood:
        mood[k] = clamp(mood[k])

    guardar_mood(mood)
    return mood
# -----------------------
# Paso del tiempo
# -----------------------
def aplicar_paso_del_tiempo(mood):
    ultima = cargar_ultima_interaccion()
    ahora = time.time()
    minutos = (ahora - ultima) / 60

    if minutos < 5:
        return mood

    mood["energia"] -= min(0.3, minutos * 0.01)

    if minutos > 30:
        mood["felicidad"] -= 0.1

    mood["energia"] = clamp(mood["energia"])
    mood["felicidad"] = clamp(mood["felicidad"])

    guardar_mood(mood)
    return mood

# -----------------------
# Ajuste por hora
# -----------------------
def actualizar_mood_por_tiempo(mood):
    hora = time.localtime().tm_hour

    if 0 <= hora < 7:
        mood["energia"] -= 0.15
        mood["felicidad"] -= 0.05
    elif 7 <= hora < 13:
        mood["energia"] += 0.1
        mood["felicidad"] += 0.05
    elif 13 <= hora < 20:
        mood["energia"] += 0.02
    else:
        mood["energia"] -= 0.1

    mood["energia"] = clamp(mood["energia"])
    mood["felicidad"] = clamp(mood["felicidad"])

    return mood