import os
from dotenv import load_dotenv
import mysql.connector

load_dotenv()

# --------------------------------------------------
# CONFIGURACIÓN (recomendable usar variables de entorno)
# --------------------------------------------------
DB_HOST = os.getenv("DB_HOST")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME")


# --------------------------------------------------
# FUNCIONES DE CONEXIÓN
# --------------------------------------------------
def obtener_conexion():
    """Crea y devuelve una nueva conexión a la base de datos."""
    return mysql.connector.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME
    )


# --------------------------------------------------
# GUARDAR RECUERDO
# --------------------------------------------------
def guardar_recuerdo(nombre, texto, tipo=None, emocion=None):
    """Guarda un recuerdo en la base de datos de forma segura."""
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        sql = """
            INSERT INTO recuerdos (nombre_nino, recuerdo, tipo, emocion)
            VALUES (%s, %s, %s, %s)
        """
        cursor.execute(sql, (nombre, texto, tipo, emocion))
        conexion.commit()
    except mysql.connector.Error as e:
        print("⚠️ Error al guardar recuerdo:", e)
    finally:
        cursor.close()
        conexion.close()


# --------------------------------------------------
# OBTENER RECUERDOS
# --------------------------------------------------
def obtener_recuerdos(nombre, limite=5):
    """
    Devuelve los recuerdos más recientes de un niño.
    Retorna una lista de diccionarios: {"recuerdo", "tipo", "emocion"}.
    """
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        sql = """
            SELECT recuerdo, tipo, emocion
            FROM recuerdos
            WHERE nombre_nino=%s
            ORDER BY fecha DESC
            LIMIT %s
        """
        cursor.execute(sql, (nombre, limite))
        resultados = cursor.fetchall()

        recuerdos = [
            {"recuerdo": r[0], "tipo": r[1], "emocion": r[2]} for r in resultados
        ]
        return recuerdos
    except mysql.connector.Error as e:
        print("⚠️ Error al obtener recuerdos:", e)
        return []
    finally:
        cursor.close()
        conexion.close()