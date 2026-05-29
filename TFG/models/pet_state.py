import json
import time
import os

# --------------------------------------------------
# ARCHIVOS DE ESTADO
# --------------------------------------------------
ARCHIVO_ESTADO = "pet_state.json"
ARCHIVO_TIEMPO = "pet_time.json"

# --------------------------------------------------
# CARGAR / GUARDAR ESTADO
# --------------------------------------------------
def cargar_estado():
    """Carga estado de todos los niños desde archivo JSON."""
    if os.path.exists(ARCHIVO_ESTADO):
        try:
            with open(ARCHIVO_ESTADO, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return {}
    return {}

def guardar_estado(estado):
    """Guarda estado de todos los niños en archivo JSON."""
    with open(ARCHIVO_ESTADO, "w", encoding="utf-8") as f:
        json.dump(estado, f, indent=2, ensure_ascii=False)

# Estado en memoria (se carga al inicio)
estado_mascota = cargar_estado()

# --------------------------------------------------
# ESTADO EMOCIONAL POR NIÑO
# --------------------------------------------------
def inicializar_nino(nombre):
    """Inicializa el estado de un niño si no existe y guarda en disco."""
    if nombre not in estado_mascota:
        estado_mascota[nombre] = {
            "confianza": 0.3,
            "interacciones": 0
        }
        guardar_estado(estado_mascota)  # ✅ Guardamos inmediatamente

def aumentar_confianza(nombre, cantidad):
    """Aumenta la confianza del niño, límite máximo 1.0."""
    inicializar_nino(nombre)
    estado_mascota[nombre]["confianza"] = min(
        1.0,
        estado_mascota[nombre]["confianza"] + cantidad
    )
    guardar_estado(estado_mascota)

def registrar_interaccion(nombre):
    """Registra una interacción y aumenta ligeramente la confianza."""
    inicializar_nino(nombre)
    estado_mascota[nombre]["interacciones"] += 1
    aumentar_confianza(nombre, 0.02)  # ya guarda automáticamente

def obtener_confianza(nombre):
    """Devuelve el nivel de confianza actual del niño."""
    inicializar_nino(nombre)
    return estado_mascota[nombre]["confianza"]

# --------------------------------------------------
# SISTEMA DE TIEMPO (REENCUENTRO)
# --------------------------------------------------
def guardar_ultima_interaccion():
    """Guarda la marca de tiempo de la última interacción."""
    with open(ARCHIVO_TIEMPO, "w") as f:
        json.dump({"ultima_interaccion": time.time()}, f)

def cargar_ultima_interaccion():
    """Carga la última interacción; si no existe, devuelve tiempo actual."""
    if not os.path.exists(ARCHIVO_TIEMPO):
        return time.time()
    with open(ARCHIVO_TIEMPO, "r") as f:
        data = json.load(f)
    return data.get("ultima_interaccion", time.time())

def detectar_reencuentro():
    """Devuelve el tipo de reencuentro según minutos desde la última interacción."""
    minutos = (time.time() - cargar_ultima_interaccion()) / 60
    if minutos < 5:
        return None
    elif minutos < 30:
        return "corto"
    elif minutos < 120:
        return "medio"
    elif minutos < 1440:
        return "largo"
    else:
        return "muy_largo"

# --------------------------------------------------
# AJUSTE DE CONFIANZA POR AUSENCIA
# --------------------------------------------------
def ajustar_confianza_por_ausencia(nombre):
    """
    Reduce la confianza si ha pasado mucho tiempo desde la última interacción.
    Retorna la cantidad de pérdida aplicada.
    """
    inicializar_nino(nombre)
    minutos = (time.time() - cargar_ultima_interaccion()) / 60

    if minutos < 30:
        return 0
    elif minutos < 120:
        perdida = 0.01
    elif minutos < 1440:
        perdida = 0.03
    elif minutos < 4320:
        perdida = 0.06
    else:
        perdida = 0.1

    estado_mascota[nombre]["confianza"] = max(
        0.1,
        estado_mascota[nombre]["confianza"] - perdida
    )
    guardar_estado(estado_mascota)
    return perdida