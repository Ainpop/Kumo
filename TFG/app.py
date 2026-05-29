from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from models.chat import procesar_mensaje_web, ninos
from models.mood_engine import cargar_mood

# --------------------------------------------------
# CONFIGURACIÓN APP
# --------------------------------------------------

app = Flask(__name__)
app.secret_key = "super_secret_key"  # cámbiala en producción


# --------------------------------------------------
# GIF
# --------------------------------------------------
def obtener_estado_simple(mood):
    if mood["felicidad"] > 0.7:
        return "feliz"
    elif mood["felicidad"] < 0.3:
        return "triste"
    elif mood["energia"] < 0.3:
        return "cansado"
    else:
        return "neutral"
    
# --------------------------------------------------
# PÁGINA INICIAL → PERFILES
# --------------------------------------------------

@app.route("/")
def perfiles():
    """
    Página principal donde se elige el niño.
    """
    return render_template("seleccionar.html", ninos=ninos)


# --------------------------------------------------
# SELECCIONAR NIÑO
# --------------------------------------------------

@app.route("/seleccionar_nino", methods=["POST"])
def seleccionar_nino():
    """
    Guarda el niño seleccionado en la sesión.
    """
    data = request.get_json()

    nino_id = data.get("nino_id")

    if not nino_id:
        return jsonify({"error": "No se recibió nino_id"}), 400

    session["nino_id"] = nino_id

    return jsonify({
        "ok": True,
        "redirect": url_for("chat")
    })


# --------------------------------------------------
# CHAT
# --------------------------------------------------

@app.route("/chat")
def chat():
    """
    Página del chat.
    Solo accesible si hay niño seleccionado.
    """
    nino_id = session.get("nino_id")

    if not nino_id:
        return redirect(url_for("perfiles"))

    return render_template("index.html", nino_id=nino_id)


# --------------------------------------------------
# ENVIAR MENSAJE CHAT
# --------------------------------------------------

@app.route("/enviar", methods=["POST"])
def enviar():
    data = request.get_json()
    user_input = data.get("mensaje", "").strip()

    if not user_input:
        return jsonify({"respuesta": "", "gif": ""})

    nino_id = session.get("nino_id")

    if not nino_id:
        return jsonify({"error": "No hay niño seleccionado"}), 400

    resultado = procesar_mensaje_web(user_input, [nino_id])
    mood_actual = resultado["mood"]

    estado = obtener_estado_simple(mood_actual)

    return jsonify({
        "respuesta": resultado["respuesta"],
        "estado": estado,
        "gif": f"/static/img/{estado}.gif"
    })

# --------------------------------------------------
# CERRAR SESIÓN (opcional pero recomendado)
# --------------------------------------------------

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("perfiles"))


# --------------------------------------------------
# RUN
# --------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True)