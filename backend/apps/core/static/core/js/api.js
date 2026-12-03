/* SILKROAD · Cliente de la API.

   Funciones compartidas por todas las pantallas para hablar con el backend
   (docs/api-contract.md). Decisión del contrato (sección 13):
   - el token de acceso vive solo en memoria;
   - el token de refresco se guarda en localStorage y, al cargar cada página,
     se usa para pedir un token de acceso nuevo. */

(function () {
    "use strict";

    const base = "/api/v1";
    const claveRefresco = "silkroad-refresh";
    const claveUsuario = "silkroad-usuario";

    let tokenAcceso = null;

    function leerRefresco() {
        try {
            return localStorage.getItem(claveRefresco);
        } catch (error) {
            return null;
        }
    }

    function guardarSesion(datos) {
        tokenAcceso = datos.access;
        try {
            localStorage.setItem(claveRefresco, datos.refresh);
            localStorage.setItem(claveUsuario, JSON.stringify(datos.usuario));
        } catch (error) {
            // Sin localStorage la sesión dura solo mientras la página esté abierta.
        }
    }

    function borrarSesion() {
        tokenAcceso = null;
        try {
            localStorage.removeItem(claveRefresco);
            localStorage.removeItem(claveUsuario);
        } catch (error) {
            // Nada que limpiar.
        }
    }

    function usuarioActual() {
        try {
            const texto = localStorage.getItem(claveUsuario);
            if (texto) {
                return JSON.parse(texto);
            }
        } catch (error) {
            return null;
        }
        return null;
    }

    // Si varias solicitudes de la misma página necesitan renovar el acceso al mismo
    // tiempo, comparten una sola llamada a /auth/refresh en lugar de hacer varias.
    let renovacionEnCurso = null;

    function renovarAcceso() {
        if (!renovacionEnCurso) {
            renovacionEnCurso = pedirAccesoNuevo();
            renovacionEnCurso.finally(function () {
                renovacionEnCurso = null;
            });
        }
        return renovacionEnCurso;
    }

    async function pedirAccesoNuevo() {
        const refresco = leerRefresco();
        if (!refresco) {
            return false;
        }
        const respuesta = await fetch(base + "/auth/refresh", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ refresh: refresco })
        });
        if (!respuesta.ok) {
            borrarSesion();
            return false;
        }
        const datos = await respuesta.json();
        tokenAcceso = datos.access;
        if (datos.refresh) {
            try {
                localStorage.setItem(claveRefresco, datos.refresh);
            } catch (error) {
                // Se sigue con el refresco anterior.
            }
        }
        return true;
    }

    // Hace una solicitud a la API. Devuelve { ok, estado, datos }.
    // Si el token venció, lo renueva una vez y reintenta.
    async function solicitar(metodo, ruta, cuerpo, opciones) {
        const extra = opciones || {};
        if (!tokenAcceso && leerRefresco()) {
            await renovarAcceso();
        }

        async function enviar() {
            const encabezados = {};
            if (cuerpo !== undefined && !(cuerpo instanceof FormData)) {
                encabezados["Content-Type"] = "application/json";
            }
            if (tokenAcceso) {
                encabezados["Authorization"] = "Bearer " + tokenAcceso;
            }
            if (extra.encabezados) {
                for (const nombre in extra.encabezados) {
                    encabezados[nombre] = extra.encabezados[nombre];
                }
            }
            let contenido = undefined;
            if (cuerpo instanceof FormData) {
                contenido = cuerpo;
            } else if (cuerpo !== undefined) {
                contenido = JSON.stringify(cuerpo);
            }
            return fetch(base + ruta, { method: metodo, headers: encabezados, body: contenido });
        }

        let respuesta = await enviar();
        if (respuesta.status === 401 && leerRefresco()) {
            const renovado = await renovarAcceso();
            if (renovado) {
                respuesta = await enviar();
            }
        }

        let datos = null;
        const texto = await respuesta.text();
        if (texto) {
            try {
                datos = JSON.parse(texto);
            } catch (error) {
                datos = null;
            }
        }
        return { ok: respuesta.ok, estado: respuesta.status, datos: datos };
    }

    async function iniciarSesion(correo, contrasena) {
        const resultado = await solicitar("POST", "/auth/login", { correo: correo, contrasena: contrasena });
        if (resultado.ok) {
            guardarSesion(resultado.datos);
        }
        return resultado;
    }

    async function cerrarSesion() {
        const refresco = leerRefresco();
        if (refresco) {
            await solicitar("POST", "/auth/logout", { refresh: refresco });
        }
        borrarSesion();
    }

    function haySesion() {
        return leerRefresco() !== null;
    }

    // Manda a iniciar sesión y vuelve a la página actual después.
    function pedirSesion() {
        const destino = location.pathname + location.search;
        location.href = "/iniciar-sesion/?siguiente=" + encodeURIComponent(destino);
    }

    function mensajeError(resultado, porDefecto) {
        if (resultado && resultado.datos && resultado.datos.error) {
            return resultado.datos.error.mensaje;
        }
        return porDefecto;
    }

    function colones(valor) {
        const numero = Number(valor);
        return "₡" + numero.toLocaleString("es-CR", { maximumFractionDigits: 0 }).replace(/\./g, " ");
    }

    function hora(textoIso) {
        return new Intl.DateTimeFormat("es-CR", {
            hour: "numeric", minute: "2-digit", hour12: true, timeZone: "America/Costa_Rica"
        }).format(new Date(textoIso));
    }

    function fechaLarga(textoIso) {
        return new Intl.DateTimeFormat("es-CR", {
            weekday: "long", day: "numeric", month: "long", year: "numeric", timeZone: "America/Costa_Rica"
        }).format(new Date(textoIso));
    }

    // "Depilación" -> "depilacion", para usar el nombre de categoría como clave.
    function clave(texto) {
        return String(texto).toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").trim();
    }

    // Enlace "Iniciar sesión" del encabezado: muestra el nombre y permite salir.
    function actualizarEncabezado() {
        const enlaces = document.querySelectorAll('a[href="/iniciar-sesion/"]');

        // Los enlaces "Cerrar sesión" invalidan el token en el servidor (RF-06).
        for (const enlace of enlaces) {
            if (enlace.textContent.indexOf("Cerrar sesión") !== -1) {
                enlace.addEventListener("click", async function (evento) {
                    evento.preventDefault();
                    await cerrarSesion();
                    location.href = "/iniciar-sesion/";
                });
            }
        }

        const usuario = usuarioActual();

        // El enlace a la agenda solo tiene sentido para el rol especialista.
        const esEspecialista = Boolean(usuario && haySesion() && usuario.rol === "especialista");
        for (const enlace of document.querySelectorAll('a[href="/agenda/"]')) {
            enlace.style.display = esEspecialista ? "" : "none";
        }

        if (!usuario || !haySesion()) {
            return;
        }
        for (const enlace of enlaces) {
            if (enlace.textContent.indexOf("Cerrar sesión") !== -1) {
                continue;
            }
            enlace.textContent = "Mi cuenta (" + usuario.nombre + ")";
            // Redirección según el rol del usuario autenticado.
            if (usuario.rol === "administrador") {

                enlace.setAttribute("href", "/panel/");

            } else if (usuario.rol === "especialista") {

                enlace.setAttribute("href", "/agenda/");

            } else {

                enlace.setAttribute("href", "/mis-citas/");

            }
        }
    }

    window.SilkRoadAPI = {
        solicitar: solicitar,
        iniciarSesion: iniciarSesion,
        cerrarSesion: cerrarSesion,
        haySesion: haySesion,
        pedirSesion: pedirSesion,
        usuarioActual: usuarioActual,
        mensajeError: mensajeError,
        colones: colones,
        hora: hora,
        fechaLarga: fechaLarga,
        clave: clave
    };

    document.addEventListener("DOMContentLoaded", actualizarEncabezado);
})();
