/* SILKROAD · Iniciar sesión y crear cuenta conectados a la API (RF-05, RF-06). */

document.addEventListener("DOMContentLoaded", function () {
    "use strict";

    const api = window.SilkRoadAPI;

    function mostrarEstado(elemento, texto, esError) {
        if (!elemento) {
            return;
        }
        elemento.hidden = false;
        elemento.textContent = texto;
        elemento.classList.toggle("is-error", esError);
    }

    function marcarCampo(idCampo, mensaje) {
        const campo = document.getElementById(idCampo);
        const error = document.getElementById(idCampo + "-error");
        if (campo) {
            campo.setAttribute("aria-invalid", mensaje ? "true" : "false");
        }
        if (error) {
            error.textContent = mensaje || "";
        }
    }

function destinoDespuesDeEntrar(usuario) {

    const siguiente = new URLSearchParams(
        location.search
    ).get("siguiente");

    const rol = usuario ? usuario.rol : null;

    // Cada rol interno tiene su pantalla principal.
    if (rol === "especialista") {

        return "/agenda/";

    }

    if (rol === "administrador") {

        return "/panel/";

    }

    // Para clientes se conserva el destino original,
    // siempre que sea una ruta interna válida.
    if (siguiente) {

        try {

            const destino = new URL(
                siguiente,
                location.origin
            );

            if (
                siguiente.startsWith("/") &&
                destino.origin === location.origin
            ) {

                return destino.pathname +
                    destino.search +
                    destino.hash;

            }

        } catch (error) {

            // Se utilizará el destino predeterminado.

        }

    }

    return "/servicios/";

}

    /* ===== Iniciar sesión ===== */

    const formularioLogin = document.getElementById("login-form");
    if (formularioLogin) {
        formularioLogin.addEventListener("submit", async function (evento) {
            evento.preventDefault();
            const correo = document.getElementById("login-email").value.trim();
            const contrasena = document.getElementById("login-password").value;
            const estado = document.getElementById("login-status");

            marcarCampo("login-email", correo ? "" : "Ingresá tu correo.");
            marcarCampo("login-password", contrasena ? "" : "Ingresá tu contraseña.");
            if (!correo || !contrasena) {
                return;
            }

            mostrarEstado(estado, "Verificando…", false);
            const resultado = await api.iniciarSesion(correo, contrasena);
            if (resultado.ok) {
                mostrarEstado(estado, "Bienvenida, " + resultado.datos.usuario.nombre + ".", false);
            location.href = destinoDespuesDeEntrar(
                resultado.datos.usuario
            );            } else {
                mostrarEstado(estado, api.mensajeError(resultado, "Correo o contraseña incorrectos."), true);
            }
        });
    }

    /* ===== Crear cuenta ===== */

    const formularioRegistro = document.getElementById("register-form");
    if (formularioRegistro) {
        // El backend responde los errores por campo con estos nombres.
        const camposApi = {
            nombre: "register-firstname",
            apellidos: "register-lastname",
            correo: "register-email",
            telefono: "register-phone",
            contrasena: "register-password"
        };

        formularioRegistro.addEventListener("submit", async function (evento) {
            evento.preventDefault();
            const estado = document.getElementById("register-status");
            const alerta = document.getElementById("register-alert");

            for (const nombreApi in camposApi) {
                marcarCampo(camposApi[nombreApi], "");
            }
            const politica = document.getElementById("register-policy");
            marcarCampo("register-policy", politica.checked ? "" : "Debés aceptar la política de privacidad.");
            if (!politica.checked) {
                return;
            }

            const cuerpo = {
                nombre: document.getElementById("register-firstname").value.trim(),
                apellidos: document.getElementById("register-lastname").value.trim(),
                telefono: document.getElementById("register-phone").value.replace(/\D/g, ""),
                correo: document.getElementById("register-email").value.trim(),
                contrasena: document.getElementById("register-password").value
            };

            mostrarEstado(estado, "Creando la cuenta…", false);
            const resultado = await api.solicitar("POST", "/auth/registro", cuerpo);

            if (resultado.ok) {
                if (alerta) {
                    alerta.hidden = true;
                }
                await api.iniciarSesion(cuerpo.correo, cuerpo.contrasena);
                mostrarEstado(estado, "Cuenta creada. Redirigiendo…", false);
                location.href = destinoDespuesDeEntrar();
                return;
            }

            const detalles = resultado.datos && resultado.datos.error ? resultado.datos.error.detalles : null;
            if (detalles) {
                for (const nombreApi in detalles) {
                    if (camposApi[nombreApi]) {
                        marcarCampo(camposApi[nombreApi], detalles[nombreApi].join(" "));
                    }
                }
            }
            if (alerta) {
                alerta.hidden = false;
            }
            mostrarEstado(estado, api.mensajeError(resultado, "No se pudo crear la cuenta."), true);
        });
    }
});
