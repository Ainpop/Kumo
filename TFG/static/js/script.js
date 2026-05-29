const mensajesDiv = document.getElementById("mensajes");
const input = document.getElementById("mensaje-input");
const boton = document.getElementById("enviar");
const mascotaImg = document.getElementById("mascota");

boton.addEventListener("click", async () => {
    const texto = input.value.trim();
    if (!texto) return;

    // -------------------------
    // MENSAJE USUARIO
    // -------------------------
    const userMsg = document.createElement("div");
    userMsg.className = "mensaje-user";
    userMsg.textContent = texto;
    mensajesDiv.appendChild(userMsg);

    input.value = "";

    // -------------------------
    // LOADING
    // -------------------------
    const loading = document.createElement("div");
    loading.className = "mensaje-bot loading";
    loading.textContent = "Kumo está pensando...";
    mensajesDiv.appendChild(loading);

    mensajesDiv.scrollTop = mensajesDiv.scrollHeight;

    try {
        const res = await fetch("/enviar", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({mensaje: texto})
        });

        const data = await res.json();

        // quitar loading
        loading.remove();

        // -------------------------
        // RESPUESTA KUMO
        // -------------------------
        const botMsg = document.createElement("div");
        botMsg.className = "mensaje-bot";
        botMsg.textContent = data.respuesta;
        mensajesDiv.appendChild(botMsg);

        // -------------------------
        // CAMBIO DE GIF
        // -------------------------
        if (data.gif) {
            mascotaImg.src = data.gif;
        }

        mensajesDiv.scrollTop = mensajesDiv.scrollHeight;

    } catch (error) {
        console.error(error);
        loading.textContent = "Ups... Kumo se ha perdido en las nubes ☁️";
    }
});