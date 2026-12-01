/* SILKROAD · Panel de cuenta (Mis citas, Mis pedidos, Perfil, Direcciones).

   Todo se lee y se guarda en la API (docs/api-contract.md):
   - barra lateral y perfil:  GET/PATCH /auth/yo
   - citas:                   GET /citas/mias, POST /citas/{id}/cancelar
   - pedidos:                 GET /pedidos, GET /pedidos/{id}
   - direcciones:             GET/POST /direcciones, PATCH/DELETE /direcciones/{id}

   Los mensajes se muestran en la página (región aria-live) en lugar de alert(),
   para que el lector de pantalla los anuncie y no bloqueen la navegación. */

(function () {
    "use strict";

    const pagina = document.body.dataset.portalPage;
    if (!pagina) {
        return;
    }

    const api = window.SilkRoadAPI;

    function $(id) {
        return document.getElementById(id);
    }

    function escaparHtml(valor) {
        const reemplazos = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };
        let resultado = "";
        const texto = String(valor === null || valor === undefined ? "" : valor);
        for (const caracter of texto) {
            if (reemplazos[caracter]) {
                resultado += reemplazos[caracter];
            } else {
                resultado += caracter;
            }
        }
        return resultado;
    }

    function soloDigitos(texto) {
        return String(texto || "").replace(/\D/g, "");
    }

    function telefonoVisible(texto) {
        const digitos = soloDigitos(texto);
        if (digitos.length === 8) {
            return digitos.slice(0, 4) + " " + digitos.slice(4);
        }
        return digitos;
    }

    // Mensaje general de la página (éxito o error), anunciado por el lector de pantalla.
    function avisar(texto, esError) {
        const aviso = $("portal-aviso");
        if (!aviso) {
            return;
        }
        aviso.textContent = texto;
        aviso.hidden = !texto;
        aviso.classList.toggle("is-error", Boolean(esError));
    }

    function estadoVacio(mensaje, textoBoton, enlace) {
        let html = '<div class="portal-empty"><p>' + escaparHtml(mensaje) + "</p>";
        if (textoBoton) {
            html += '<a class="portal-outline" href="' + enlace + '">' + escaparHtml(textoBoton) + "</a>";
        }
        html += "</div>";
        return html;
    }

    function cargando(contenedor) {
        contenedor.setAttribute("aria-busy", "true");
        contenedor.innerHTML =
            '<div class="portal-cargando" aria-hidden="true"></div>' +
            '<div class="portal-cargando" aria-hidden="true"></div>';
    }

    function listo(contenedor, html) {
        contenedor.innerHTML = html;
        contenedor.setAttribute("aria-busy", "false");
    }

    // Marca un campo como inválido y asocia el mensaje (aria-describedby ya apunta a él).
    function marcarCampo(campo, mensaje) {
        if (!campo) {
            return true;
        }
        campo.setAttribute("aria-invalid", mensaje ? "true" : "false");
        const error = $(campo.id + "-error");
        if (error) {
            error.textContent = mensaje || "";
        }
        return !mensaje;
    }

    function enfocarPrimerError(formulario) {
        const campo = formulario.querySelector('[aria-invalid="true"]');
        if (campo) {
            campo.focus();
        }
    }

    /* ========== Pestañas (Próximas / Historial) ========== */

    function iniciarPestanas() {
        const pestanas = [];
        for (const pestana of document.querySelectorAll(".portal-tab")) {
            pestanas.push(pestana);
        }

        function activar(elegida) {
            for (const pestana of pestanas) {
                const activa = pestana === elegida;
                pestana.classList.toggle("is-active", activa);
                pestana.setAttribute("aria-selected", String(activa));
                pestana.tabIndex = activa ? 0 : -1;
                const panel = $(pestana.getAttribute("aria-controls"));
                if (panel) {
                    panel.hidden = !activa;
                }
            }
        }

        for (let indice = 0; indice < pestanas.length; indice++) {
            const pestana = pestanas[indice];
            pestana.addEventListener("click", function () {
                activar(pestana);
            });
            pestana.addEventListener("keydown", function (evento) {
                let siguiente = -1;
                if (evento.key === "ArrowRight") {
                    siguiente = (indice + 1) % pestanas.length;
                } else if (evento.key === "ArrowLeft") {
                    siguiente = (indice - 1 + pestanas.length) % pestanas.length;
                } else if (evento.key === "Home") {
                    siguiente = 0;
                } else if (evento.key === "End") {
                    siguiente = pestanas.length - 1;
                }
                if (siguiente >= 0) {
                    evento.preventDefault();
                    activar(pestanas[siguiente]);
                    pestanas[siguiente].focus();
                }
            });
        }
    }

    function contarEnPestana(idPestana, texto, cantidad) {
        const pestana = $(idPestana);
        if (pestana) {
            pestana.textContent = texto + " (" + cantidad + ")";
        }
    }

    /* ========== Barra lateral con los datos reales de la sesión ========== */

    function iniciales(usuario) {
        let resultado = "";
        if (usuario.nombre) {
            resultado += usuario.nombre.trim().charAt(0);
        }
        if (usuario.apellidos) {
            resultado += usuario.apellidos.trim().charAt(0);
        }
        return resultado.toUpperCase();
    }

    const nombresRol = { cliente: "Cliente", administrador: "Administración", especialista: "Especialista" };

    function pintarPersona(usuario) {
        for (const elemento of document.querySelectorAll("[data-portal-nombre]")) {
            elemento.textContent = usuario.nombre + " " + usuario.apellidos;
        }
        for (const elemento of document.querySelectorAll("[data-portal-iniciales]")) {
            elemento.textContent = iniciales(usuario);
        }
        let desde = nombresRol[usuario.rol] || usuario.rol;
        if (usuario.fecha_registro) {
            const fecha = new Intl.DateTimeFormat("es-CR", {
                month: "long", year: "numeric", timeZone: "America/Costa_Rica"
            }).format(new Date(usuario.fecha_registro));
            desde += " desde " + fecha;
        }
        for (const elemento of document.querySelectorAll("[data-portal-desde]")) {
            elemento.textContent = desde;
        }
    }

    async function cargarUsuario() {
        const resultado = await api.solicitar("GET", "/auth/yo");
        if (resultado.estado === 401) {
            api.pedirSesion();
            return null;
        }
        if (!resultado.ok) {
            avisar("No se pudieron cargar los datos de tu cuenta. Recargá la página.", true);
            return null;
        }
        pintarPersona(resultado.datos);
        return resultado.datos;
    }

    /* ========== Mis citas (RF-10) ========== */

    const estadosCita = { confirmada: "Confirmada", cancelada: "Cancelada", completada: "Completada" };

    function tarjetaCita(cita, esHistorial) {
        const inicio = new Date(cita.inicio);
        const zona = "America/Costa_Rica";
        const mes = new Intl.DateTimeFormat("es-CR", { month: "short", timeZone: zona })
            .format(inicio).replace(".", "").toUpperCase();
        const dia = new Intl.DateTimeFormat("es-CR", { day: "2-digit", timeZone: zona }).format(inicio);
        const cuando = new Intl.DateTimeFormat("es-CR", {
            weekday: "long", day: "numeric", month: "long", timeZone: zona
        }).format(inicio);
        const minutos = Math.round((new Date(cita.fin) - inicio) / 60000);
        const menosDe24 = inicio.getTime() - Date.now() < 24 * 3600000;

        let clase = "ok";
        if (cita.estado === "cancelada") {
            clase = "warn";
        } else if (cita.estado === "completada") {
            clase = "neutral";
        }

        let acciones = "";
        if (esHistorial) {
            acciones = '<a class="portal-outline" href="/reservar/?servicio=' + cita.servicio.id + '">Reservar de nuevo</a>';
        } else if (menosDe24) {
            acciones = '<small class="portal-disabled-note">Faltan menos de 24 h: no se puede cancelar en línea.</small>';
        } else {
            acciones =
                '<button type="button" class="portal-quiet" data-cancelar="' + cita.id + '">Cancelar cita</button>' +
                '<span class="portal-confirmar" data-confirmar-cancelar="' + cita.id + '" hidden>' +
                "<span>¿Cancelar esta cita?</span>" +
                '<button type="button" class="portal-peligro" data-si-cancelar="' + cita.id + '">Sí, cancelar</button>' +
                '<button type="button" class="portal-quiet" data-no-cancelar="' + cita.id + '">No</button>' +
                "</span>";
        }

        return (
            '<article class="portal-card">' +
            '<div class="portal-card-main">' +
            '<div class="portal-date" aria-hidden="true"><small>' + mes + "</small><strong>" + dia + "</strong></div>" +
            '<div class="portal-card-info">' +
            '<div class="portal-card-title"><h2>' + escaparHtml(cita.servicio.nombre) + "</h2>" +
            '<span class="portal-status ' + clase + '">' + escaparHtml(estadosCita[cita.estado] || cita.estado) + "</span></div>" +
            '<div class="portal-card-meta">' +
            "<span>" + escaparHtml(cuando) + ", " + escaparHtml(api.hora(cita.inicio)) + " · " + minutos + " min</span>" +
            "<span>" + (cita.especialista ? "Especialista asignada" : "Especialista por asignar") + "</span>" +
            "</div></div></div>" +
            '<div class="portal-card-actions">' + acciones + "</div>" +
            "</article>"
        );
    }

    async function cargarCitas() {
        const proximas = $("appointment-upcoming");
        const historial = $("appointment-history");
        cargando(proximas);

        const resultado = await api.solicitar("GET", "/citas/mias?page_size=100");
        if (!resultado.ok) {
            listo(proximas, estadoVacio("No se pudieron cargar tus citas. Intentá de nuevo en un momento."));
            return;
        }

        const listaProximas = [];
        const listaHistorial = [];
        for (const cita of resultado.datos.resultados) {
            const esFutura = new Date(cita.inicio).getTime() > Date.now();
            if (cita.estado === "confirmada" && esFutura) {
                listaProximas.push(cita);
            } else {
                listaHistorial.push(cita);
            }
        }
        listaProximas.sort(function (a, b) {
            return new Date(a.inicio) - new Date(b.inicio);
        });

        let htmlProximas = "";
        for (const cita of listaProximas) {
            htmlProximas += tarjetaCita(cita, false);
        }
        let htmlHistorial = "";
        for (const cita of listaHistorial) {
            htmlHistorial += tarjetaCita(cita, true);
        }

        contarEnPestana("tab-upcoming", "Próximas", listaProximas.length);
        contarEnPestana("tab-history", "Historial", listaHistorial.length);
        listo(proximas, htmlProximas || estadoVacio("No tenés citas próximas.", "Reservar una cita", "/servicios/"));
        listo(historial, htmlHistorial || estadoVacio("Todavía no hay citas en tu historial."));
    }

    function iniciarCitas() {
        // Un solo manejador para todos los botones de las tarjetas (se vuelven a pintar al recargar).
        $("appointment-upcoming").addEventListener("click", async function (evento) {
            const boton = evento.target.closest("button");
            if (!boton) {
                return;
            }
            if (boton.dataset.cancelar) {
                boton.hidden = true;
                const confirmar = document.querySelector('[data-confirmar-cancelar="' + boton.dataset.cancelar + '"]');
                confirmar.hidden = false;
                confirmar.querySelector("[data-si-cancelar]").focus();
            } else if (boton.dataset.noCancelar) {
                const id = boton.dataset.noCancelar;
                document.querySelector('[data-confirmar-cancelar="' + id + '"]').hidden = true;
                const original = document.querySelector('[data-cancelar="' + id + '"]');
                original.hidden = false;
                original.focus();
            } else if (boton.dataset.siCancelar) {
                boton.disabled = true;
                const respuesta = await api.solicitar("POST", "/citas/" + boton.dataset.siCancelar + "/cancelar");
                if (respuesta.ok) {
                    avisar("La cita se canceló y el horario quedó libre.", false);
                } else {
                    avisar(api.mensajeError(respuesta, "No se pudo cancelar la cita."), true);
                }
                await cargarCitas();
            }
        });
        cargarCitas();
    }

    /* ========== Mis pedidos (RF-17) ========== */

    const estadosPedido = {
        pendiente_pago: "Pendiente de pago",
        pagado: "Pagado",
        en_preparacion: "En preparación",
        enviado: "En camino",
        entregado: "Entregado",
        cancelado: "Cancelado"
    };

    function esPedidoTerminado(pedido) {
        return pedido.estado === "entregado" || pedido.estado === "cancelado";
    }

    function tarjetaPedido(pedido) {
        const nombres = [];
        for (const linea of pedido.lineas) {
            nombres.push(linea.cantidad + " × " + linea.nombre);
        }
        let clase = "warn";
        if (pedido.estado === "entregado" || pedido.estado === "pagado") {
            clase = "ok";
        } else if (pedido.estado === "cancelado") {
            clase = "neutral";
        }
        return (
            '<article class="portal-card portal-card-pedido">' +
            '<div class="portal-card-info">' +
            '<div class="portal-card-title"><h2>Pedido #' + pedido.id + "</h2>" +
            '<span class="portal-status ' + clase + '">' + escaparHtml(estadosPedido[pedido.estado] || pedido.estado) + "</span></div>" +
            '<div class="portal-order-meta">Total: <strong>' + api.colones(pedido.total) + "</strong> (envío " + api.colones(pedido.envio) + ")</div>" +
            '<p class="portal-order-products">' + escaparHtml(nombres.join(" · ") || "Sin productos") + "</p>" +
            "</div>" +
            '<div class="portal-card-actions">' +
            '<button type="button" class="portal-outline" aria-expanded="false" aria-controls="detalle-pedido-' + pedido.id +
            '" data-pedido="' + pedido.id + '">Ver detalle</button></div>' +
            '<div class="portal-detalle" id="detalle-pedido-' + pedido.id + '" hidden></div>' +
            "</article>"
        );
    }

    function htmlDetallePedido(pedido) {
        let html = '<table class="portal-tabla"><caption>Productos del pedido #' + pedido.id + "</caption>" +
            '<thead><tr><th scope="col">Producto</th><th scope="col">Cantidad</th><th scope="col">Subtotal</th></tr></thead><tbody>';
        for (const linea of pedido.lineas) {
            let subtotal = linea.subtotal;
            if (subtotal === undefined) {
                subtotal = Number(linea.precio_unitario) * linea.cantidad;
            }
            html += "<tr><td>" + escaparHtml(linea.nombre) + "</td><td>" + linea.cantidad + "</td><td>" + api.colones(subtotal) + "</td></tr>";
        }
        html += "</tbody></table>";

        const historial = pedido.historial || [];
        if (historial.length) {
            html += '<h3 class="portal-subtitulo">Historial del pedido</h3><ol class="portal-historial">';
            for (const cambio of historial) {
                const estado = estadosPedido[cambio.estado_nuevo] || cambio.estado_nuevo || "";
                let fecha = "";
                if (cambio.fecha) {
                    fecha = new Date(cambio.fecha).toLocaleString("es-CR", { timeZone: "America/Costa_Rica" });
                }
                html += "<li><strong>" + escaparHtml(estado) + "</strong> <span>" + escaparHtml(fecha) + "</span></li>";
            }
            html += "</ol>";
        }
        return html;
    }

    async function cargarPedidos() {
        const actuales = $("orders-current");
        const historial = $("orders-history");
        cargando(actuales);

        const resultado = await api.solicitar("GET", "/pedidos?page_size=100");
        if (!resultado.ok) {
            listo(actuales, estadoVacio("No se pudieron cargar tus pedidos. Intentá de nuevo en un momento."));
            return;
        }
        let htmlActuales = "";
        let htmlHistorial = "";
        let cuentaActuales = 0;
        let cuentaHistorial = 0;
        for (const pedido of resultado.datos.resultados) {
            if (esPedidoTerminado(pedido)) {
                htmlHistorial += tarjetaPedido(pedido);
                cuentaHistorial += 1;
            } else {
                htmlActuales += tarjetaPedido(pedido);
                cuentaActuales += 1;
            }
        }
        contarEnPestana("tab-orders-current", "En proceso", cuentaActuales);
        contarEnPestana("tab-orders-history", "Historial", cuentaHistorial);
        listo(actuales, htmlActuales || estadoVacio("No tenés pedidos en proceso.", "Ir a la tienda", "/tienda/"));
        listo(historial, htmlHistorial || estadoVacio("Todavía no hay pedidos en tu historial."));
    }

    async function alternarDetalle(boton) {
        const panel = $("detalle-pedido-" + boton.dataset.pedido);
        const abierto = boton.getAttribute("aria-expanded") === "true";
        if (abierto) {
            panel.hidden = true;
            boton.setAttribute("aria-expanded", "false");
            boton.textContent = "Ver detalle";
            return;
        }
        if (!panel.dataset.cargado) {
            panel.innerHTML = '<p class="portal-order-meta">Cargando detalle…</p>';
            panel.hidden = false;
            const respuesta = await api.solicitar("GET", "/pedidos/" + boton.dataset.pedido);
            if (!respuesta.ok) {
                panel.innerHTML = '<p class="portal-order-meta">' + escaparHtml(api.mensajeError(respuesta, "No se pudo cargar el pedido.")) + "</p>";
                return;
            }
            panel.innerHTML = htmlDetallePedido(respuesta.datos);
            panel.dataset.cargado = "si";
        }
        panel.hidden = false;
        boton.setAttribute("aria-expanded", "true");
        boton.textContent = "Ocultar detalle";
    }

    function iniciarPedidos() {
        for (const id of ["orders-current", "orders-history"]) {
            $(id).addEventListener("click", function (evento) {
                const boton = evento.target.closest("[data-pedido]");
                if (boton) {
                    alternarDetalle(boton);
                }
            });
        }
        cargarPedidos();
    }

    /* ========== Perfil (GET/PATCH /auth/yo) ========== */

    function iniciarPerfil(usuario) {
        const formulario = $("profile-form");
        const nombre = $("profile-first");
        const apellidos = $("profile-last");
        const correo = $("profile-email");
        const telefono = $("profile-phone");
        const boton = $("profile-submit");
        const mensaje = $("profile-feedback");

        function rellenar(datos) {
            nombre.value = datos.nombre;
            apellidos.value = datos.apellidos;
            correo.value = datos.correo;
            telefono.value = telefonoVisible(datos.telefono);
        }

        rellenar(usuario);
        boton.disabled = false;

        function validar() {
            let valido = true;
            if (!marcarCampo(nombre, nombre.value.trim().length < 2 ? "Ingresá al menos 2 caracteres." : "")) {
                valido = false;
            }
            if (!marcarCampo(apellidos, apellidos.value.trim().length < 2 ? "Ingresá al menos 2 caracteres." : "")) {
                valido = false;
            }
            if (!marcarCampo(telefono, soloDigitos(telefono.value).length !== 8 ? "El teléfono debe tener 8 dígitos." : "")) {
                valido = false;
            }
            return valido;
        }

        formulario.addEventListener("submit", async function (evento) {
            evento.preventDefault();
            mensaje.textContent = "";
            mensaje.classList.remove("is-error");
            if (!validar()) {
                enfocarPrimerError(formulario);
                return;
            }

            boton.disabled = true;
            mensaje.textContent = "Guardando…";
            const respuesta = await api.solicitar("PATCH", "/auth/yo", {
                nombre: nombre.value.trim(),
                apellidos: apellidos.value.trim(),
                telefono: soloDigitos(telefono.value)
            });
            boton.disabled = false;

            if (respuesta.ok) {
                rellenar(respuesta.datos);
                pintarPersona(respuesta.datos);
                mensaje.textContent = "Tus datos se guardaron.";
                return;
            }

            // El backend devuelve los errores por campo con los nombres de la API.
            const camposApi = { nombre: nombre, apellidos: apellidos, telefono: telefono };
            const detalles = respuesta.datos && respuesta.datos.error ? respuesta.datos.error.detalles : null;
            if (detalles) {
                for (const nombreApi in detalles) {
                    if (camposApi[nombreApi]) {
                        marcarCampo(camposApi[nombreApi], detalles[nombreApi].join(" "));
                    }
                }
            }
            mensaje.textContent = api.mensajeError(respuesta, "No se pudieron guardar los cambios.");
            mensaje.classList.add("is-error");
            enfocarPrimerError(formulario);
        });
    }

    /* ========== Direcciones (CU-09) ========== */

    function iniciarDirecciones() {
        const formulario = $("address-form");
        const lista = $("address-list");
        const titulo = $("address-form-title");
        const principal = $("address-default");
        const mensaje = $("address-feedback");
        const botonNueva = $("address-add");

        // Campo del formulario -> nombre en la API.
        const campos = {
            provincia: $("address-province"),
            canton: $("address-canton"),
            distrito: $("address-district"),
            detalle: $("address-line"),
            telefono: $("address-phone")
        };

        let direcciones = [];
        let editando = null;

        function tarjetaDireccion(direccion) {
            let html = '<article class="portal-address-card"><div>';
            if (direccion.predeterminada) {
                html += '<span class="portal-default">Principal</span>';
            }
            html += "<h2>" + escaparHtml(direccion.distrito) + ", " + escaparHtml(direccion.canton) + "</h2>";
            html += "<p>" + escaparHtml(direccion.detalle) + "\n" +
                escaparHtml(direccion.canton) + ", " + escaparHtml(direccion.provincia) + "\n" +
                "Tel. " + escaparHtml(telefonoVisible(direccion.telefono)) + "</p>";
            html += '</div><div class="portal-address-actions">';
            html += '<button type="button" class="portal-outline" data-editar="' + direccion.id + '">Editar</button>';
            if (!direccion.predeterminada) {
                html += '<button type="button" class="portal-quiet" data-principal="' + direccion.id + '">Hacer principal</button>';
            }
            html += '<button type="button" class="portal-quiet" data-eliminar="' + direccion.id + '">Eliminar</button>';
            html += '<span class="portal-confirmar" data-confirmar-eliminar="' + direccion.id + '" hidden>' +
                "<span>¿Eliminar esta dirección?</span>" +
                '<button type="button" class="portal-peligro" data-si-eliminar="' + direccion.id + '">Sí, eliminar</button>' +
                '<button type="button" class="portal-quiet" data-no-eliminar="' + direccion.id + '">No</button></span>';
            html += "</div></article>";
            return html;
        }

        function pintar() {
            let html = "";
            for (const direccion of direcciones) {
                html += tarjetaDireccion(direccion);
            }
            listo(lista, html || estadoVacio("Todavía no tenés direcciones guardadas. Agregá una para comprar más rápido."));
        }

        async function cargar() {
            cargando(lista);
            const respuesta = await api.solicitar("GET", "/direcciones");
            if (!respuesta.ok) {
                listo(lista, estadoVacio("No se pudieron cargar tus direcciones."));
                return;
            }
            direcciones = respuesta.datos;
            pintar();
        }

        function buscar(id) {
            for (const direccion of direcciones) {
                if (String(direccion.id) === String(id)) {
                    return direccion;
                }
            }
            return null;
        }

        function limpiarErrores() {
            for (const nombreApi in campos) {
                marcarCampo(campos[nombreApi], "");
            }
            mensaje.textContent = "";
            mensaje.classList.remove("is-error");
        }

        function abrir(id) {
            editando = id;
            formulario.reset();
            limpiarErrores();
            if (id) {
                const direccion = buscar(id);
                titulo.textContent = "Editar dirección";
                for (const nombreApi in campos) {
                    campos[nombreApi].value = nombreApi === "telefono" ? telefonoVisible(direccion.telefono) : direccion[nombreApi];
                }
                principal.checked = direccion.predeterminada;
            } else {
                titulo.textContent = "Nueva dirección";
                principal.checked = direcciones.length === 0;
            }
            formulario.hidden = false;
            botonNueva.setAttribute("aria-expanded", "true");
            formulario.scrollIntoView({ behavior: "smooth", block: "start" });
            campos.provincia.focus();
        }

        function cerrar() {
            formulario.hidden = true;
            editando = null;
            botonNueva.setAttribute("aria-expanded", "false");
            botonNueva.focus();
        }

        function validar() {
            let valido = true;
            for (const nombreApi in campos) {
                const valor = campos[nombreApi].value.trim();
                let error = valor ? "" : "Este campo es obligatorio.";
                if (nombreApi === "telefono" && valor && soloDigitos(valor).length !== 8) {
                    error = "El teléfono debe tener 8 dígitos.";
                }
                if (!marcarCampo(campos[nombreApi], error)) {
                    valido = false;
                }
            }
            return valido;
        }

        botonNueva.setAttribute("aria-controls", "address-form");
        botonNueva.setAttribute("aria-expanded", "false");
        botonNueva.addEventListener("click", function () {
            abrir(null);
        });
        $("address-cancel").addEventListener("click", cerrar);

        formulario.addEventListener("submit", async function (evento) {
            evento.preventDefault();
            limpiarErrores();
            if (!validar()) {
                enfocarPrimerError(formulario);
                return;
            }
            const cuerpo = {
                provincia: campos.provincia.value.trim(),
                canton: campos.canton.value.trim(),
                distrito: campos.distrito.value.trim(),
                detalle: campos.detalle.value.trim(),
                telefono: soloDigitos(campos.telefono.value),
                predeterminada: principal.checked
            };
            mensaje.textContent = "Guardando…";
            let respuesta;
            if (editando) {
                respuesta = await api.solicitar("PATCH", "/direcciones/" + editando, cuerpo);
            } else {
                respuesta = await api.solicitar("POST", "/direcciones", cuerpo);
            }
            if (respuesta.ok) {
                const eraEdicion = Boolean(editando);
                cerrar();
                await cargar();
                avisar(eraEdicion ? "La dirección se actualizó." : "La dirección se guardó.", false);
                return;
            }
            const detalles = respuesta.datos && respuesta.datos.error ? respuesta.datos.error.detalles : null;
            if (detalles) {
                for (const nombreApi in detalles) {
                    if (campos[nombreApi]) {
                        marcarCampo(campos[nombreApi], detalles[nombreApi].join(" "));
                    }
                }
            }
            mensaje.textContent = api.mensajeError(respuesta, "No se pudo guardar la dirección.");
            mensaje.classList.add("is-error");
            enfocarPrimerError(formulario);
        });

        lista.addEventListener("click", async function (evento) {
            const boton = evento.target.closest("button");
            if (!boton) {
                return;
            }
            if (boton.dataset.editar) {
                abrir(boton.dataset.editar);
            } else if (boton.dataset.principal) {
                const respuesta = await api.solicitar("PATCH", "/direcciones/" + boton.dataset.principal, { predeterminada: true });
                if (respuesta.ok) {
                    await cargar();
                    avisar("Se cambió tu dirección principal.", false);
                } else {
                    avisar(api.mensajeError(respuesta, "No se pudo cambiar la dirección principal."), true);
                }
            } else if (boton.dataset.eliminar) {
                boton.hidden = true;
                const confirmar = lista.querySelector('[data-confirmar-eliminar="' + boton.dataset.eliminar + '"]');
                confirmar.hidden = false;
                confirmar.querySelector("[data-si-eliminar]").focus();
            } else if (boton.dataset.noEliminar) {
                const id = boton.dataset.noEliminar;
                lista.querySelector('[data-confirmar-eliminar="' + id + '"]').hidden = true;
                const original = lista.querySelector('[data-eliminar="' + id + '"]');
                original.hidden = false;
                original.focus();
            } else if (boton.dataset.siEliminar) {
                boton.disabled = true;
                const respuesta = await api.solicitar("DELETE", "/direcciones/" + boton.dataset.siEliminar);
                if (respuesta.ok) {
                    await cargar();
                    avisar("La dirección se eliminó.", false);
                    botonNueva.focus();
                } else {
                    boton.disabled = false;
                    avisar(api.mensajeError(respuesta, "No se pudo eliminar la dirección."), true);
                }
            }
        });

        cargar();
    }

    /* ========== Arranque ========== */

    async function arrancar() {
        iniciarPestanas();
        if (!api.haySesion()) {
            api.pedirSesion();
            return;
        }
        const usuario = await cargarUsuario();
        if (!usuario) {
            return;
        }

        if (pagina === "mis-citas") {
            iniciarCitas();
        } else if (pagina === "mis-pedidos") {
            iniciarPedidos();
        } else if (pagina === "perfil") {
            iniciarPerfil(usuario);
        } else if (pagina === "direcciones") {
            iniciarDirecciones();
        }
    }

    arrancar();
})();
