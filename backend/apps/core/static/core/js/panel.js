/* SILKROAD · Panel administrativo conectado a la API.

   - Indicadores:   GET  /admin/dashboard                 (RF-23)
   - Horario (DSL): GET/PUT /admin/horario, POST /admin/horario/validar (RF-22)
   - ETL CSV:       POST /admin/importaciones y /admin/importaciones/{id}/confirmar (RF-28)

   La autorización la decide el backend (RNF-03): si el usuario no es
   administrador, la API responde 403 y aquí solo se muestra el aviso. */

document.addEventListener("DOMContentLoaded", async function () {
    "use strict";

    const api = window.SilkRoadAPI;
    const $ = function (id) { return document.getElementById(id); };

    if (!api.haySesion()) {
        api.pedirSesion();
        return;
    }

    function escapeHtml(text) {
        return String(text).replace(/[&<>"']/g, function (c) {
            return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
        });
    }

    /* ===== Indicadores ===== */

    // Rechazo comprensible: qué pasó y a dónde puede ir la persona.
    function mostrarAccesoDenegado() {
        const caja = $("panel-access");
        caja.replaceChildren();
        const titulo = document.createElement("strong");
        titulo.textContent = "Esta sección es solo para el personal administrativo.";
        const detalle = document.createElement("span");
        const usuario = api.usuarioActual();
        detalle.textContent = usuario
            ? " Iniciaste sesión como " + usuario.nombre + ", que no tiene permisos de administración."
            : "";
        const acciones = document.createElement("span");
        acciones.className = "panel-access-actions";
        const cuenta = document.createElement("a");
        cuenta.href = "/mis-citas/";
        cuenta.textContent = "Ir a mi cuenta";
        const otra = document.createElement("a");
        otra.href = "/iniciar-sesion/?siguiente=%2Fpanel%2F";
        otra.textContent = "Entrar con otra cuenta";
        otra.addEventListener("click", async function (evento) {
            evento.preventDefault();
            await api.cerrarSesion();
            location.href = otra.href;
        });
        acciones.append(cuenta, " · ", otra);
        caja.append(titulo, detalle, document.createElement("br"), acciones);
    }

    const dashboard = await api.solicitar("GET", "/admin/dashboard");
    if (!dashboard.ok) {
        if (dashboard.estado === 403) {
            mostrarAccesoDenegado();
        } else if (dashboard.estado === 401) {
            api.pedirSesion();
        } else {
            $("panel-access").textContent = api.mensajeError(dashboard, "No se pudo cargar el panel.");
        }
        return;
    }
    $("panel-content").hidden = false;

    const labels = [
        ["citas_hoy", "Citas de hoy", false],
        ["pedidos_nuevos", "Pedidos nuevos", false],
        ["ventas_hoy", "Ventas de hoy", true],
        ["productos_stock_bajo", "Productos con stock bajo", false]
    ];
    let html = "";
    for (const item of labels) {
        const value = item[2] ? api.colones(dashboard.datos[item[0]]) : dashboard.datos[item[0]];
        html += '<div class="cart-line"><span>' + item[1] + "</span><strong>" + value + "</strong></div>";
    }
    $("dash-values").innerHTML = html;

    /* ===== Horario con el DSL ===== */

    const current = await api.solicitar("GET", "/admin/horario");
    if (current.ok) {
        $("dsl-source").value = current.datos.fuente;
    }

    function showDsl(result, saved) {
        const box = $("dsl-result");
        const data = result.datos || {};
        const errors = data.errores || (data.error && data.error.detalles && data.error.detalles.errores) || [];
        const warnings = data.advertencias || [];
        let out = "";

        if (result.ok && (data.valido === undefined || data.valido)) {
            out += "<strong>" + (saved ? "Horario guardado y aplicado." : "Las reglas son válidas.") + "</strong>";
            if (data.reglas) {
                out += "<br>" + data.reglas.horarios.length + " franjas de atención, " +
                    data.reglas.feriados.length + " feriados, " + data.reglas.bloqueos.length + " bloqueos.";
            }
            if (saved && data.citas_afectadas && data.citas_afectadas.length) {
                out += "<br>Citas que quedan fuera del nuevo horario (no se cancelaron): " +
                    data.citas_afectadas.length + ".";
            }
            box.classList.remove("is-error");
        } else {
            box.classList.add("is-error");
            if (errors.length === 0) {
                out += escapeHtml(api.mensajeError(result, "Las reglas tienen errores."));
            }
        }
        for (const e of errors) {
            out += "<br>Línea " + e.linea + ", columna " + e.columna + ": " + escapeHtml(e.mensaje);
        }
        for (const w of warnings) {
            out += "<br>Advertencia (línea " + w.linea + "): " + escapeHtml(w.mensaje);
        }
        box.innerHTML = out;
    }

    $("dsl-validate").addEventListener("click", async function () {
        const r = await api.solicitar("POST", "/admin/horario/validar", { fuente: $("dsl-source").value });
        showDsl(r, false);
    });

    $("dsl-save").addEventListener("click", async function () {
        const r = await api.solicitar("PUT", "/admin/horario", { fuente: $("dsl-source").value });
        showDsl(r, r.ok);
    });

    /* ===== Importación CSV ===== */

    let importId = null;

    function showImport(data) {
        let out = "<strong>" + (data.estado === "aplicada" ? "Importación aplicada." : "Vista previa (todavía no se guardó nada).") + "</strong><br>" +
            "Filas leídas: " + data.filas_totales + " · válidas: " + data.validas +
            " · rechazadas: " + data.rechazadas + "<br>" +
            "Se crean: " + data.crear + " · se actualizan: " + data.actualizar;
        for (const e of data.errores) {
            out += "<br>Fila " + e.fila + " (" + escapeHtml(e.campo) + "): " + escapeHtml(e.mensaje);
        }
        $("csv-result").innerHTML = out;
        $("csv-result").classList.remove("is-error");
    }

    $("csv-preview").addEventListener("click", async function () {
        const file = $("csv-file").files[0];
        if (!file) {
            $("csv-result").textContent = "Elegí un archivo CSV.";
            $("csv-result").classList.add("is-error");
            return;
        }
        const form = new FormData();
        form.append("archivo", file);
        const r = await api.solicitar("POST", "/admin/importaciones", form);
        if (!r.ok) {
            $("csv-result").textContent = api.mensajeError(r, "No se pudo leer el archivo.");
            $("csv-result").classList.add("is-error");
            $("csv-confirm").hidden = true;
            return;
        }
        importId = r.datos.id;
        showImport(r.datos);
        $("csv-confirm").hidden = r.datos.validas === 0;
    });

    $("csv-confirm").addEventListener("click", async function () {
        if (!importId) return;
        const r = await api.solicitar("POST", "/admin/importaciones/" + importId + "/confirmar");
        if (!r.ok) {
            $("csv-result").textContent = api.mensajeError(r, "No se pudo confirmar.");
            $("csv-result").classList.add("is-error");
            return;
        }
        showImport(r.datos);
        $("csv-confirm").hidden = true;
        importId = null;
    });
});
