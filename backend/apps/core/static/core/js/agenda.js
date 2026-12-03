
/* ==========================================
   SILKROAD ESTÉTICA
   AGENDA DEL ESPECIALISTA
   RF-12 | HU-15 | CU-10 | CU-11
   ========================================== */

document.addEventListener("DOMContentLoaded", function () {

    "use strict";

    const api = window.SilkRoadAPI;

    const elementos = {
        contenido: document.getElementById("agenda-content"),
        bienvenida: document.getElementById("agenda-bienvenida"),
        estado: document.getElementById("agenda-status"),
        error: document.getElementById("agenda-error"),

        formulario: document.getElementById("agenda-filters"),
        fecha: document.getElementById("agenda-fecha"),
        filtroEstado: document.getElementById("agenda-estado"),

        buscar: document.getElementById("agenda-buscar"),
        limpiar: document.getElementById("agenda-limpiar"),

        total: document.getElementById("agenda-total"),
        confirmadas: document.getElementById("agenda-confirmadas"),
        completadas: document.getElementById("agenda-completadas"),

        lista: document.getElementById("agenda-list"),
        vacio: document.getElementById("agenda-empty"),
        cantidad: document.getElementById("agenda-results-count"),

        paginacion: document.getElementById("agenda-pagination"),
        pagina: document.getElementById("agenda-page"),
        anterior: document.getElementById("agenda-anterior"),
        siguiente: document.getElementById("agenda-siguiente"),

        dialogo: document.getElementById("agenda-dialog"),
        dialogoTexto: document.getElementById("agenda-dialog-text"),
        dialogoCancelar: document.getElementById("agenda-dialog-cancel"),
        dialogoConfirmar: document.getElementById("agenda-dialog-confirm"),

        tema: document.getElementById("agenda-theme"),
        salir: document.getElementById("agenda-logout")
    };

    let citas = [];
    let citasFiltradas = [];

    let paginaActual = 1;
    const tamanoPagina = 20;

    let citaSeleccionada = null;
    let cargando = false;
    let procesando = false;

    /* ==========================================
       MENSAJES
       ========================================== */

    function mostrarEstado(mensaje, exito) {

        elementos.estado.textContent = mensaje;
        elementos.estado.hidden = false;

        elementos.estado.classList.toggle(
            "agenda-message-success",
            Boolean(exito)
        );

    }

    function ocultarEstado() {

        elementos.estado.hidden = true;
        elementos.estado.textContent = "";

        elementos.estado.classList.remove(
            "agenda-message-success"
        );

    }

    function mostrarError(mensaje) {

        elementos.error.textContent = mensaje;
        elementos.error.hidden = false;

    }

    function ocultarError() {

        elementos.error.hidden = true;
        elementos.error.textContent = "";

    }

    /* ==========================================
       AUTENTICACIÓN Y AUTORIZACIÓN
       ========================================== */

    function solicitarInicioSesion() {

        elementos.contenido.hidden = true;

        citas = [];
        citasFiltradas = [];

        elementos.lista.replaceChildren();

        api.pedirSesion();

    }

    function gestionarErrorApi(resultado, mensaje) {

        if (resultado.estado === 401) {

            solicitarInicioSesion();
            return;

        }

        if (resultado.estado === 403) {

            elementos.contenido.hidden = true;

            citas = [];
            citasFiltradas = [];

            elementos.lista.replaceChildren();

            mostrarError(
                "No tienes autorización para acceder a esta operación."
            );

            return;

        }

        mostrarError(
            api.mensajeError(resultado, mensaje)
        );

    }

    async function verificarSesion() {

        if (!api) {

            ocultarEstado();

            mostrarError(
                "No se pudo cargar el cliente de la API."
            );

            return false;

        }

        if (!api.haySesion()) {

            solicitarInicioSesion();

            return false;

        }

        try {

            // El backend determina el rol real del usuario.
            // No se confía únicamente en localStorage.

            const resultado = await api.solicitar(
                "GET",
                "/auth/yo"
            );

            if (!resultado.ok) {

                ocultarEstado();

                gestionarErrorApi(
                    resultado,
                    "No se pudo verificar la sesión."
                );

                return false;

            }

            const usuario = resultado.datos;

            if (!usuario || usuario.rol !== "especialista") {

                ocultarEstado();

                elementos.contenido.hidden = true;

                mostrarError(
                    "Esta sección está disponible únicamente " +
                    "para usuarios con el rol especialista."
                );

                return false;

            }

            elementos.bienvenida.textContent =
                "Hola, " + usuario.nombre +
                ". Consulta tus citas asignadas y registra " +
                "los servicios atendidos.";

            elementos.contenido.hidden = false;

            ocultarEstado();

            return true;

        } catch (error) {

            ocultarEstado();

            mostrarError(
                "No se pudo conectar con el servidor. " +
                "Verifica tu conexión e inténtalo nuevamente."
            );

            return false;

        }

    }

    /* ==========================================
       CONSULTA DE CITAS
       ========================================== */

    function cambiarCarga(valor) {

        cargando = valor;

        elementos.buscar.disabled = valor;
        elementos.limpiar.disabled = valor;

        elementos.fecha.disabled = valor;
        elementos.filtroEstado.disabled = valor;

        elementos.anterior.disabled = valor;
        elementos.siguiente.disabled = valor;

        elementos.lista.setAttribute(
            "aria-busy",
            String(valor)
        );

    }

    async function cargarCitas(mensajeExito) {

        if (cargando || procesando) {

            return;

        }

        cambiarCarga(true);

        ocultarError();

        mostrarEstado("Cargando citas asignadas...", false);

        elementos.lista.replaceChildren();

        elementos.vacio.hidden = true;
        elementos.paginacion.hidden = true;

        citas = [];
        citasFiltradas = [];

        actualizarResumen();

        elementos.cantidad.textContent = "Cargando...";

        try {

            let paginaApi = 1;
            let totalPaginas = 1;

            const nuevasCitas = [];

            // El endpoint permite filtrar por fecha,
            // pero no por estado.
            //
            // Se recuperan todas las páginas de la fecha
            // seleccionada y se filtra el estado localmente.

            do {

                const parametros = new URLSearchParams();

                parametros.set("page", String(paginaApi));
                parametros.set("page_size", "100");

                if (elementos.fecha.value) {

                    parametros.set(
                        "fecha",
                        elementos.fecha.value
                    );

                }

                const resultado = await api.solicitar(
                    "GET",
                    "/especialista/citas?" +
                    parametros.toString()
                );

                if (!resultado.ok) {

                    ocultarEstado();

                    gestionarErrorApi(
                        resultado,
                        "No se pudieron consultar las citas."
                    );

                    return;

                }

                const datos = resultado.datos;

                if (!datos || !Array.isArray(datos.resultados)) {

                    throw new Error(
                        "Respuesta de agenda inválida."
                    );

                }

                for (const cita of datos.resultados) {

                    nuevasCitas.push(cita);

                }

                totalPaginas = Number(datos.paginas) || 0;

                paginaApi += 1;

            } while (paginaApi <= totalPaginas);

            citas = nuevasCitas;

            paginaActual = 1;

            actualizarResumen();
            aplicarFiltros();

            if (mensajeExito) {

                mostrarEstado(mensajeExito, true);

            } else {

                ocultarEstado();

            }

        } catch (error) {

            ocultarEstado();

            mostrarError(
                "Ocurrió un error al cargar la agenda. " +
                "Intenta buscar las citas nuevamente."
            );

            elementos.cantidad.textContent =
                "No se pudieron cargar los resultados";

        } finally {

            cambiarCarga(false);

            actualizarPaginacion();

        }

    }

    /* ==========================================
       RESUMEN Y FILTROS
       ========================================== */

    function actualizarResumen() {

        let confirmadas = 0;
        let completadas = 0;

        for (const cita of citas) {

            if (cita.estado === "confirmada") {

                confirmadas += 1;

            }

            if (cita.estado === "completada") {

                completadas += 1;

            }

        }

        elementos.total.textContent = String(citas.length);

        elementos.confirmadas.textContent =
            String(confirmadas);

        elementos.completadas.textContent =
            String(completadas);

    }

    function aplicarFiltros() {

        const estado = elementos.filtroEstado.value;

        citasFiltradas = [];

        for (const cita of citas) {

            if (!estado || cita.estado === estado) {

                citasFiltradas.push(cita);

            }

        }

        paginaActual = 1;

        renderizarCitas();

    }

    function nombreEstado(estado) {

        if (estado === "confirmada") {

            return "Confirmada";

        }

        if (estado === "completada") {

            return "Completada";

        }

        if (estado === "cancelada") {

            return "Cancelada";

        }

        return "Estado desconocido";

    }

    /* ==========================================
       CONSTRUCCIÓN DE TARJETAS
       ========================================== */

    function crearElemento(etiqueta, clase, texto) {

        const elemento = document.createElement(etiqueta);

        if (clase) {

            elemento.className = clase;

        }

        if (texto !== undefined) {

            elemento.textContent = texto;

        }

        return elemento;

    }

    function crearTarjeta(cita) {

        // Se utiliza textContent en lugar de innerHTML
        // para evitar interpretar datos como HTML.

        const tarjeta = crearElemento(
            "article",
            "agenda-card"
        );

        const informacion = crearElemento(
            "div",
            "agenda-card-info"
        );

        const identificador = crearElemento(
            "span",
            "agenda-card-id",
            "Cita #" + cita.id
        );

        const nombreServicio = cita.servicio
            ? cita.servicio.nombre
            : "Servicio";

        const titulo = crearElemento(
            "h3",
            "agenda-card-title",
            nombreServicio
        );

        const fecha = crearElemento(
            "p",
            "agenda-card-date",
            api.fechaLarga(cita.inicio)
        );

        const hora = crearElemento(
            "p",
            "agenda-card-hour",
            api.hora(cita.inicio) +
            " — " +
            api.hora(cita.fin)
        );

        informacion.append(
            identificador,
            titulo,
            fecha,
            hora
        );

        const acciones = crearElemento(
            "div",
            "agenda-card-actions"
        );

        const indicador = crearElemento(
            "span",
            "agenda-badge",
            nombreEstado(cita.estado)
        );

        if (
            cita.estado === "confirmada" ||
            cita.estado === "completada" ||
            cita.estado === "cancelada"
        ) {

            indicador.classList.add(
                "agenda-badge-" + cita.estado
            );

        }

        acciones.appendChild(indicador);

        const yaEmpezo = new Date(cita.inicio).getTime() <= Date.now();

        if (cita.estado === "confirmada" && !yaEmpezo) {

            // El backend rechaza marcar atendida una cita que todavía no empieza.
            acciones.appendChild(
                crearElemento(
                    "span",
                    "agenda-help",
                    "Se podrá marcar al iniciar la cita"
                )
            );

        }

        if (cita.estado === "confirmada" && yaEmpezo) {

            const boton = crearElemento(
                "button",
                "agenda-primary-button",
                "Marcar atendida"
            );

            boton.type = "button";

            boton.setAttribute(
                "aria-label",
                "Marcar atendida la cita " + cita.id +
                " de " + nombreServicio
            );

            boton.addEventListener("click", function () {

                abrirConfirmacion(cita);

            });

            acciones.appendChild(boton);

        }

        if (cita.estado === "completada") {

            const texto = crearElemento(
                "span",
                "agenda-help",
                "Servicio atendido"
            );

            acciones.appendChild(texto);

        }

        tarjeta.append(informacion, acciones);

        return tarjeta;

    }

    /* ==========================================
       RENDERIZADO Y PAGINACIÓN
       ========================================== */

    function renderizarCitas() {

        elementos.lista.replaceChildren();

        const total = citasFiltradas.length;

        elementos.cantidad.textContent =
            total + (total === 1 ? " resultado" : " resultados");

        elementos.vacio.hidden = total !== 0;

        const inicio = (paginaActual - 1) * tamanoPagina;

        const fin = Math.min(
            inicio + tamanoPagina,
            total
        );

        for (let indice = inicio; indice < fin; indice += 1) {

            const tarjeta = crearTarjeta(
                citasFiltradas[indice]
            );

            elementos.lista.appendChild(tarjeta);

        }

        actualizarPaginacion();

    }

    function actualizarPaginacion() {

        const totalPaginas = Math.max(
            1,
            Math.ceil(citasFiltradas.length / tamanoPagina)
        );

        elementos.paginacion.hidden = totalPaginas <= 1;

        elementos.pagina.textContent =
            "Página " + paginaActual +
            " de " + totalPaginas;

        elementos.anterior.disabled =
            cargando || procesando || paginaActual <= 1;

        elementos.siguiente.disabled =
            cargando || procesando ||
            paginaActual >= totalPaginas;

    }

    elementos.anterior.addEventListener("click", function () {

        if (paginaActual > 1 && !cargando && !procesando) {

            paginaActual -= 1;

            renderizarCitas();

        }

    });

    elementos.siguiente.addEventListener("click", function () {

        const totalPaginas = Math.ceil(
            citasFiltradas.length / tamanoPagina
        );

        if (
            paginaActual < totalPaginas &&
            !cargando &&
            !procesando
        ) {

            paginaActual += 1;

            renderizarCitas();

        }

    });

    /* ==========================================
       MARCAR CITA COMO ATENDIDA
       ========================================== */

    function abrirConfirmacion(cita) {

        if (
            procesando ||
            cargando ||
            cita.estado !== "confirmada"
        ) {

            return;

        }

        citaSeleccionada = cita;

        elementos.dialogoTexto.textContent =
            "¿Deseas marcar como atendida la cita #" +
            cita.id + " de " + cita.servicio.nombre + "?";

        elementos.dialogo.showModal();

    }

    elementos.dialogoCancelar.addEventListener(
        "click",
        function () {

            if (!procesando) {

                elementos.dialogo.close();

                citaSeleccionada = null;

            }

        }
    );

    elementos.dialogo.addEventListener(
        "cancel",
        function (evento) {

            if (procesando) {

                evento.preventDefault();

            } else {

                citaSeleccionada = null;

            }

        }
    );

    async function marcarAtendida() {

        if (!citaSeleccionada || procesando) {

            return;

        }

        const citaId = citaSeleccionada.id;

        procesando = true;

        elementos.dialogoConfirmar.disabled = true;
        elementos.dialogoCancelar.disabled = true;

        elementos.dialogoConfirmar.textContent =
            "Guardando...";

        ocultarError();

        let completada = false;

        try {

            const resultado = await api.solicitar(
                "POST",
                "/especialista/citas/" +
                encodeURIComponent(citaId) +
                "/atender"
            );

            elementos.dialogo.close();

            if (!resultado.ok) {

                gestionarErrorApi(
                    resultado,
                    "No se pudo marcar la cita como atendida."
                );

            } else {

                completada = true;

            }

        } catch (error) {

            elementos.dialogo.close();

            mostrarError(
                "No se pudo confirmar la operación. " +
                "Actualiza la agenda para comprobar " +
                "el estado de la cita antes de reintentar."
            );

        } finally {

            procesando = false;

            citaSeleccionada = null;

            elementos.dialogoConfirmar.disabled = false;
            elementos.dialogoCancelar.disabled = false;

            elementos.dialogoConfirmar.textContent =
                "Confirmar atención";

        }

        if (completada) {

            await cargarCitas(
                "La cita #" + citaId +
                " fue marcada como atendida correctamente."
            );

        }

    }

    elementos.dialogoConfirmar.addEventListener(
        "click",
        marcarAtendida
    );

    /* ==========================================
       EVENTOS DE FILTROS
       ========================================== */

    elementos.formulario.addEventListener(
        "submit",
        function (evento) {

            evento.preventDefault();

            cargarCitas();

        }
    );

    elementos.limpiar.addEventListener(
        "click",
        function () {

            elementos.fecha.value = "";
            elementos.filtroEstado.value = "";

            cargarCitas();

        }
    );

    elementos.filtroEstado.addEventListener(
        "change",
        function () {

            if (!cargando && !procesando) {

                aplicarFiltros();

            }

        }
    );

    /* ==========================================
       MODO OSCURO
       ========================================== */

    function actualizarBotonTema() {

        const oscuro = document.documentElement.classList
            .contains("dark-mode");

        elementos.tema.textContent = oscuro
            ? "Modo claro"
            : "Modo oscuro";

        elementos.tema.setAttribute(
            "aria-pressed",
            String(oscuro)
        );

    }

    elementos.tema.addEventListener(
        "click",
        function () {

            const oscuro = document.documentElement.classList
                .toggle("dark-mode");

            try {

                localStorage.setItem(
                    "silkroad-theme",
                    oscuro ? "dark" : "light"
                );

            } catch (error) {

                // El tema permanece activo en esta página.

            }

            actualizarBotonTema();

        }
    );

    /* ==========================================
       CERRAR SESIÓN
       ========================================== */

    elementos.salir.addEventListener(
        "click",
        async function () {

            if (!api) {

                return;

            }

            elementos.salir.disabled = true;

            try {

                await api.cerrarSesion();

                location.href = "/iniciar-sesion/";

            } catch (error) {

                mostrarError(
                    "No se pudo cerrar sesión. " +
                    "Intenta nuevamente."
                );

                elementos.salir.disabled = false;

            }

        }
    );

    /* ==========================================
       INICIALIZACIÓN
       ========================================== */

    async function iniciar() {

        actualizarBotonTema();

        const autorizado = await verificarSesion();

        if (autorizado) {

            await cargarCitas();

        }

    }

    iniciar();

});
