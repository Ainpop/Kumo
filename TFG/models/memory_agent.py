import os
from dotenv import load_dotenv
from openai import OpenAI
from .database import guardar_recuerdo, obtener_recuerdos
from .pet_state import aumentar_confianza
import json

load_dotenv()

# -----------------------
# Configuración de OpenAI
# -----------------------
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# -------------------------------
# 1️⃣ Analizar mensaje y extraer recuerdos
# -------------------------------
def analizar_memoria(nombre, mensaje_usuario):
    """
    Detecta recuerdos importantes de un niño a partir de un mensaje.
    Devuelve lista de recuerdos estructurados.
    """
    prompt = f"""
Analiza el siguiente mensaje de un niño y detecta recuerdos importantes.

Mensaje:
"{mensaje_usuario}"

Si hay algo recordable, devuelve JSON válido con esta estructura:

[
  {{
    "recuerdo": "texto corto",
    "tipo": "mascota | hobby | emoción | miedo | preferencia | general",
    "emocion": "alegría | tristeza | miedo | enfado | neutral"
  }}
]

Si NO hay recuerdos, devuelve [].
SOLO devuelve JSON válido.
"""

    try:
        response = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0
        )
        recuerdos = json.loads(response.choices[0].message.content.strip())

        for r in recuerdos:
            tipo = r.get("tipo", "general")
            # --- Ajustar confianza ---
            if tipo == "emoción":
                aumentar_confianza(nombre, 0.07)
            elif tipo == "miedo":
                aumentar_confianza(nombre, 0.10)
            elif tipo in ["hobby", "mascota"]:
                aumentar_confianza(nombre, 0.05)
            else:
                aumentar_confianza(nombre, 0.03)

            # --- Guardar recuerdo ---
            guardar_recuerdo(nombre, r["recuerdo"], r["tipo"], r["emocion"])

            print(f"(🧠 Recuerdo guardado para {nombre}: {r['recuerdo']} | tipo: {r['tipo']} | emoción: {r['emocion']})")

        return recuerdos

    except Exception as e:
        print("⚠️ Error analizando memoria:", e)
        return []

# -------------------------------
# 2️⃣ Generar reacción inicial
# -------------------------------
def generar_reaccion_inicial(nombre, nuevos_recuerdos):
    """
    Genera reacción SOLO si es la primera vez
    que aparece un recuerdo.
    """
    recuerdos_previos = obtener_recuerdos(nombre)
    reacciones = []

    for r in nuevos_recuerdos:
        ya_existia = any(rp["recuerdo"] == r["recuerdo"] for rp in recuerdos_previos[:-1])
        if ya_existia:
            continue

        tipo, rec_text, emocion = r["tipo"], r["recuerdo"], r["emocion"]
        if tipo == "mascota":
            reacciones.append(f"🐶 ¡Qué bonito! ¿Cómo está {rec_text}?")
        elif tipo == "hobby":
            reacciones.append(f"🎨 ¡Qué guay que te guste {rec_text}!")
        elif tipo == "miedo":
            reacciones.append(f"😱 Entiendo que {rec_text} pueda dar miedo.")
        elif tipo == "emoción":
            reacciones.append(f"🙂 Veo que te sientes {emocion}.")
        elif tipo == "preferencia":
            reacciones.append(f"😄 ¡Genial que te guste {rec_text}!")

    return " ".join(reacciones)

# -------------------------------
# 3️⃣ Resumir recuerdos
# -------------------------------
def resumir_recuerdos(nombre, recuerdos):
    """
    Condensa recuerdos para contexto de largo plazo.
    """
    if not recuerdos:
        return ""

    texto = "\n".join(
        f"- {r['recuerdo']} (tipo:{r.get('tipo','general')}, emoción:{r.get('emocion','neutral')})"
        for r in recuerdos
    )

    prompt = f"""
Estos son recuerdos de un niño llamado {nombre}:

{texto}

Crea un resumen corto para que una mascota virtual recuerde
la personalidad del niño.

Reglas:
- 3-5 frases máximo
- Natural y emocional
- Sin listas
"""

    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7
    )

    return response.choices[0].message.content.strip()