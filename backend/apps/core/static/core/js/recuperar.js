/* SILKROAD · Recuperar contraseña (RF-07).

   Paso 1: POST /auth/recuperar con el correo. Responde 202 siempre, exista o no la cuenta,
           para no revelar qué correos están registrados.
   Paso 2: POST /auth/recuperar/confirmar con el código y la contraseña nueva. El código es de
           un solo uso y vence en 30 minutos. */

document.addEventListener("DOMContentLoaded", function () {
    "use strict";

    const api = window.SilkRoadAPI;
    const formularioCorreo = document.getElementById("recover-form");
    const formularioCambio = document.getElementById("reset-form");
    if (!formularioCorreo || !formularioCambio) {
        return;
    }

    function marcar(idCampo, mensaje) {
        const campo = document.getElementById(idCampo);
        const error = document.getElementById(idCampo + "-error");
        campo.setAttribute("aria-invalid", mensaje ? "true" : "false");
        campo.closest(".account-field").classList.toggle("is-invalid", Boolean(mensaje));
        error.textContent = mensaje || "";
        if (mensaje) {
            campo.focus();
        }
    }

    function estado(id, texto) {
        const elemento = document.getElementById(id);
        elemento.hidden = !texto;
        elemento.textContent = texto || "";
    }

    formularioCorreo.addEventListener("submit", async function (evento) {
        evento.preventDefault();
        const correo = document.getElementById("recover-email").value.trim();
        if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(correo)) {
            marcar("recover-email", "Ingresá un correo válido.");
            return;
        }
        marcar("recover-email", "");
        const boton = formularioCorreo.querySelector("button");
        boton.disabled = true;
        estado("recover-status", "Enviando…");
        const resultado = await api.solicitar("POST", "/auth/recuperar", { correo: correo });
        boton.disabled = false;
        if (!resultado.ok) {
            estado("recover-status", api.mensajeError(resultado, "No se pudo enviar el código. Intentá de nuevo."));
            return;
        }
        estado("recover-status", "Si " + correo + " tiene una cuenta, le enviamos un código. Escribilo abajo con tu contraseña nueva.");
        formularioCambio.hidden = false;
        document.getElementById("reset-token").focus();
    });

    formularioCambio.addEventListener("submit", async function (evento) {
        evento.preventDefault();
        const token = document.getElementById("reset-token").value.trim();
        const contrasena = document.getElementById("reset-password").value;
        marcar("reset-token", "");
        marcar("reset-password", "");
        if (!token) {
            marcar("reset-token", "Escribí el código que te enviamos.");
            return;
        }
        if (contrasena.length < 8) {
            marcar("reset-password", "La contraseña debe tener al menos 8 caracteres.");
            return;
        }
        const boton = formularioCambio.querySelector("button");
        boton.disabled = true;
        estado("reset-status", "Guardando…");
        const resultado = await api.solicitar("POST", "/auth/recuperar/confirmar", {
            token: token, contrasena_nueva: contrasena
        });
        boton.disabled = false;
        if (resultado.ok) {
            formularioCorreo.hidden = true;
            formularioCambio.replaceChildren();
            const listo = document.createElement("p");
            listo.className = "account-status";
            listo.setAttribute("role", "status");
            listo.textContent = "Tu contraseña se cambió. Ya podés iniciar sesión con la nueva.";
            const enlace = document.createElement("a");
            enlace.className = "account-submit";
            enlace.href = "/iniciar-sesion/";
            enlace.textContent = "Iniciar sesión";
            enlace.style.display = "grid";
            enlace.style.placeItems = "center";
            enlace.style.textDecoration = "none";
            formularioCambio.append(listo, enlace);
            enlace.focus();
            return;
        }
        const detalles = resultado.datos && resultado.datos.error ? resultado.datos.error.detalles : null;
        if (detalles && detalles.contrasena_nueva) {
            marcar("reset-password", detalles.contrasena_nueva.join(" "));
            estado("reset-status", "");
            return;
        }
        estado("reset-status", api.mensajeError(resultado, "El código no es válido o ya venció. Pedí uno nuevo."));
    });
});
