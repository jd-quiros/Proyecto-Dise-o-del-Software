/* SilkRoad · Reserva de citas conectada a la API.

   - Servicio:        GET  /servicios/{id}                 (RF-04)
   - Disponibilidad:  GET  /servicios/{id}/disponibilidad   (RF-08, usa el horario del DSL)
   - Reservar:        POST /citas                           (RF-09)
   - Sugerencias:     GET  /servicios/{id}/sugerencias      (RF-27, BeautyAdvisor Agent) */

(() => {
    "use strict";

    const mount = document.querySelector(".booking-page");
    if (!mount) return;

    const api = window.SilkRoadAPI;
    const $ = id => document.getElementById(id);

    const photos = {
        cejas: "https://images.pexels.com/photos/3993449/pexels-photo-3993449.jpeg?auto=compress&cs=tinysrgb&w=1000",
        cabello: "https://images.pexels.com/photos/3993443/pexels-photo-3993443.jpeg?auto=compress&cs=tinysrgb&w=1000",
        otro: "https://images.pexels.com/photos/3985360/pexels-photo-3985360.jpeg?auto=compress&cs=tinysrgb&w=1000"
    };
    const galleryPhotos = [photos.cejas, photos.otro, photos.cabello];

    const serviceId = Number(new URLSearchParams(location.search).get("servicio"));
    if (!Number.isInteger(serviceId) || serviceId <= 0) {
        window.location.replace("/servicios/");
        return;
    }

    let service = null;
    let photo = photos.otro;

    /* ==========================================
       FECHAS
       ========================================== */

    const dateFormatter = new Intl.DateTimeFormat("es-CR", {
        day: "numeric", month: "long", year: "numeric"
    });

    const today = new Date();
    today.setHours(0, 0, 0, 0);

    let month = new Date(today.getFullYear(), today.getMonth(), 1);
    let chosenDate = null;
    let chosenSlot = null;   // { inicio, fin } tal como los devuelve la API
    let slots = [];          // lista de { inicio, fin, libre }
    let dayReason = "";

    const dayKey = date => [
        date.getFullYear(),
        String(date.getMonth() + 1).padStart(2, "0"),
        String(date.getDate()).padStart(2, "0")
    ].join("-");

    const weekday = date => new Intl.DateTimeFormat("es-CR", { weekday: "long" }).format(date);
    const prettyDate = date => date ? dateFormatter.format(date) : "Por elegir";
    const labelDate = date => date
        ? weekday(date) + " " + date.getDate() + " de " +
          new Intl.DateTimeFormat("es-CR", { month: "long" }).format(date)
        : "Elegí un día";

    function showError(text) {
        $("booking-error").textContent = text || "";
    }

    /* ==========================================
       CALENDARIO
       ========================================== */

    function mobileDays() {
        const container = $("booking-mobile-days");
        container.replaceChildren();
        for (let offset = 0; offset < 5; offset++) {
            const date = new Date(today);
            date.setDate(today.getDate() + offset);
            const button = document.createElement("button");
            button.type = "button";
            button.innerHTML = "<span>" +
                new Intl.DateTimeFormat("es-CR", { weekday: "short" }).format(date) +
                "</span><strong>" + date.getDate() + "</strong>";
            button.classList.toggle("is-selected", !!chosenDate && dayKey(date) === dayKey(chosenDate));
            button.addEventListener("click", () => pickDate(date));
            container.append(button);
        }
    }

    function calendar() {
        const title = new Intl.DateTimeFormat("es-CR", { month: "long", year: "numeric" }).format(month);
        $("booking-month-title").textContent = title[0].toUpperCase() + title.slice(1);
        $("booking-prev-month").disabled =
            month.getFullYear() === today.getFullYear() && month.getMonth() === today.getMonth();

        const grid = $("booking-calendar");
        grid.replaceChildren();
        const first = (new Date(month.getFullYear(), month.getMonth(), 1).getDay() + 6) % 7;
        for (let i = 0; i < first; i++) {
            grid.append(document.createElement("span"));
        }
        const count = new Date(month.getFullYear(), month.getMonth() + 1, 0).getDate();
        for (let day = 1; day <= count; day++) {
            const date = new Date(month.getFullYear(), month.getMonth(), day);
            const button = document.createElement("button");
            button.type = "button";
            button.textContent = String(day);
            button.disabled = date < today;
            button.classList.toggle("is-today", dayKey(date) === dayKey(today));
            const selected = !!chosenDate && dayKey(date) === dayKey(chosenDate);
            button.classList.toggle("is-selected", selected);
            button.setAttribute("aria-label", prettyDate(date));
            if (selected) button.setAttribute("aria-pressed", "true");
            button.addEventListener("click", () => pickDate(date));
            grid.append(button);
        }
        mobileDays();
    }

    async function pickDate(date) {
        chosenDate = new Date(date);
        chosenSlot = null;
        month = new Date(date.getFullYear(), date.getMonth(), 1);
        $("booking-suggestions").hidden = true;
        showError("");
        calendar();
        await loadSlots();
        renderSlots();
        updateSummary();
    }

    /* ==========================================
       DISPONIBILIDAD REAL
       ========================================== */

    // Pide los bloques libres a la API. Los huecos entre bloques libres (en horas
    // y medias horas) se muestran como "No disponible": al tocarlos se consulta
    // al agente BeautyAdvisor para que sugiera alternativas.
    async function loadSlots() {
        slots = [];
        dayReason = "";
        $("booking-slots").innerHTML = "<p>Consultando disponibilidad…</p>";
        const result = await api.solicitar(
            "GET", "/servicios/" + serviceId + "/disponibilidad?fecha=" + dayKey(chosenDate)
        );
        if (!result.ok) {
            showError(api.mensajeError(result, "No se pudo consultar la disponibilidad."));
            return;
        }
        const free = result.datos.bloques;
        dayReason = result.datos.motivo || "";
        if (free.length === 0) return;

        const step = 30 * 60000;
        const libres = {};
        for (const bloque of free) {
            libres[new Date(bloque.inicio).getTime()] = bloque;
        }
        const start = new Date(free[0].inicio).getTime();
        const end = new Date(free[free.length - 1].inicio).getTime();
        for (let t = start; t <= end; t += step) {
            if (libres[t]) {
                slots.push({ inicio: libres[t].inicio, fin: libres[t].fin, libre: true });
            } else {
                slots.push({ inicio: new Date(t).toISOString(), fin: null, libre: false });
            }
        }
    }

    function renderSlots() {
        const container = $("booking-slots");
        container.replaceChildren();
        $("booking-selected-day-label").textContent = labelDate(chosenDate);

        if (chosenDate && slots.length === 0) {
            const p = document.createElement("p");
            p.textContent = dayReason === "feriado"
                ? "Ese día es feriado. Elegí otra fecha."
                : "No hay horarios disponibles ese día. Elegí otra fecha.";
            container.append(p);
            return;
        }

        for (const slot of slots) {
            const button = document.createElement("button");
            button.type = "button";
            button.innerHTML = api.hora(slot.inicio) +
                "<span>" + (slot.libre ? "Disponible" : "No disponible") + "</span>";
            button.classList.toggle("is-full", !slot.libre);
            button.classList.toggle("is-selected", !!chosenSlot && chosenSlot.inicio === slot.inicio);
            button.addEventListener("click", () => {
                if (!slot.libre) {
                    showSuggestions(slot.inicio);
                    return;
                }
                chooseSlot(slot);
            });
            container.append(button);
        }
    }

    function chooseSlot(slot) {
        chosenSlot = { inicio: slot.inicio, fin: slot.fin };
        $("booking-suggestions").hidden = true;
        showError("");
        renderSlots();
        updateSummary();
    }

    /* ==========================================
       AGENTE BEAUTYADVISOR
       ========================================== */

    async function showSuggestions(requestedIso) {
        const box = $("booking-suggestions");
        const list = $("booking-suggestions-list");
        box.hidden = false;
        list.replaceChildren();
        $("booking-suggestions-text").textContent = "BeautyAdvisor está buscando horarios cercanos…";

        const result = await api.solicitar(
            "GET", "/servicios/" + serviceId + "/sugerencias?inicio=" + encodeURIComponent(requestedIso)
        );
        if (!result.ok) {
            $("booking-suggestions-text").textContent =
                "El asistente no está disponible ahora; elegí un horario de la lista.";
            return;
        }
        const alternatives = result.datos.alternativas;
        $("booking-suggestions-text").textContent = alternatives.length
            ? "BeautyAdvisor te sugiere estos horarios cercanos:"
            : (result.datos.mensaje || "No hay alternativas cercanas.");

        for (const alt of alternatives) {
            const button = document.createElement("button");
            button.type = "button";
            const sameDay = chosenDate && dayKey(new Date(alt.inicio)) === dayKey(chosenDate);
            button.textContent = (sameDay ? "" : prettyDate(new Date(alt.inicio)) + ", ") +
                api.hora(alt.inicio) + " · Sugerido";
            button.addEventListener("click", async () => {
                const altDate = new Date(alt.inicio);
                altDate.setHours(0, 0, 0, 0);
                if (!chosenDate || dayKey(altDate) !== dayKey(chosenDate)) {
                    await pickDate(altDate);
                }
                chooseSlot({ inicio: alt.inicio, fin: alt.fin });
                showStage("calendar");
            });
            list.append(button);
        }
    }

    /* ==========================================
       BEAUTYADVISOR CON IA (POST /servicios/{id}/asistente)
       ========================================== */

    function describirOpcion(iso) {
        const fecha = new Date(iso);
        const dia = new Intl.DateTimeFormat("es-CR", {
            weekday: "short", day: "numeric", month: "short", timeZone: "America/Costa_Rica"
        }).format(fecha);
        return dia + ", " + api.hora(iso);
    }

    async function elegirOpcionDelAsistente(opcion) {
        // La fecha del calendario se toma en hora de Costa Rica, igual que el resto de la página.
        const partes = new Intl.DateTimeFormat("en-CA", {
            year: "numeric", month: "2-digit", day: "2-digit", timeZone: "America/Costa_Rica"
        }).format(new Date(opcion.inicio)).split("-");
        const fecha = new Date(Number(partes[0]), Number(partes[1]) - 1, Number(partes[2]));
        await pickDate(fecha);
        chooseSlot({ inicio: opcion.inicio, fin: opcion.fin });
        $("booking-to-review").focus();
    }

    async function preguntarAlAsistente(evento) {
        evento.preventDefault();
        const campo = $("booking-advisor-text");
        const boton = $("booking-advisor-send");
        const resultado = $("booking-advisor-result");
        const texto = campo.value.trim();

        resultado.replaceChildren();
        if (!texto) {
            campo.setAttribute("aria-invalid", "true");
            const aviso = document.createElement("p");
            aviso.className = "is-error";
            aviso.textContent = "Escribí cuándo te queda bien, por ejemplo: el sábado en la mañana.";
            resultado.append(aviso);
            campo.focus();
            return;
        }
        campo.setAttribute("aria-invalid", "false");
        boton.disabled = true;
        boton.textContent = "Buscando…";
        const espera = document.createElement("p");
        espera.textContent = "BeautyAdvisor está revisando la agenda…";
        resultado.append(espera);

        const respuesta = await api.solicitar("POST", "/servicios/" + serviceId + "/asistente", { texto: texto });
        boton.disabled = false;
        boton.textContent = "Buscar";
        resultado.replaceChildren();

        if (!respuesta.ok) {
            const error = document.createElement("p");
            error.className = "is-error";
            if (respuesta.estado === 429) {
                error.textContent = "Hiciste muchas consultas seguidas. Esperá un minuto o elegí en el calendario.";
            } else {
                error.textContent = api.mensajeError(respuesta, "El asistente no respondió. Elegí un horario en el calendario.");
            }
            resultado.append(error);
            return;
        }

        const mensaje = document.createElement("p");
        mensaje.textContent = respuesta.datos.mensaje;
        resultado.append(mensaje);

        const opciones = respuesta.datos.opciones;
        if (opciones.length) {
            const lista = document.createElement("div");
            lista.className = "booking-advisor-options";
            for (const opcion of opciones) {
                const elegir = document.createElement("button");
                elegir.type = "button";
                elegir.textContent = describirOpcion(opcion.inicio);
                elegir.setAttribute("aria-label", "Elegir " + api.fechaLarga(opcion.inicio) + " a las " + api.hora(opcion.inicio));
                elegir.addEventListener("click", function () {
                    elegirOpcionDelAsistente(opcion);
                });
                lista.append(elegir);
            }
            resultado.append(lista);
        }

        const origen = document.createElement("span");
        origen.className = "booking-advisor-origin";
        if (respuesta.datos.origen === "ia") {
            origen.textContent = "Sugerido por IA · verificado con la agenda";
        } else {
            origen.textContent = "Sugerido por reglas (asistente IA no disponible)";
        }
        resultado.append(origen);
    }

    $("booking-advisor").addEventListener("submit", preguntarAlAsistente);

    /* ==========================================
       RESUMEN Y ETAPAS
       ========================================== */

    function updateSummary() {
        $("summary-date").textContent = prettyDate(chosenDate);
        $("summary-time").textContent = chosenSlot ? api.hora(chosenSlot.inicio) : "Por elegir";
        $("booking-to-review").disabled = !(chosenDate && chosenSlot);
    }

    function showStage(next) {
        mount.dataset.mobileStep = next;
        document.querySelectorAll(".booking-stage").forEach(section => {
            const current = section.dataset.stage;
            section.hidden = current === "detail" ? false : current !== next;
        });
        document.querySelector('[data-stage="detail"]').hidden = next === "confirmed";
        if (next === "detail") {
            $("booking-to-review").disabled = !(chosenDate && chosenSlot);
        }
        window.scrollTo({ top: 0, behavior: "instant" });
    }

    /* ==========================================
       CONFIRMAR (POST /citas)
       ========================================== */

    async function confirm() {
        if (!(chosenDate && chosenSlot)) return;
        if (!api.haySesion()) {
            api.pedirSesion();
            return;
        }
        const button = $("booking-confirm");
        button.disabled = true;
        button.textContent = "Confirmando…";

        const result = await api.solicitar("POST", "/citas", {
            servicio_id: serviceId,
            inicio: chosenSlot.inicio
        });

        button.disabled = false;
        button.textContent = "Confirmar cita";

        if (result.ok) {
            const cita = result.datos;
            $("confirmed-service").textContent = cita.servicio.nombre;
            $("confirmed-date").textContent = api.fechaLarga(cita.inicio);
            $("confirmed-time").textContent = api.hora(cita.inicio) + " – " + api.hora(cita.fin);
            $("confirmed-price").textContent = api.colones(service.precio);
            showStage("confirmed");
            return;
        }

        if (result.estado === 401) {
            api.pedirSesion();
            return;
        }

        // 409 horario_ocupado: otra persona tomó el horario. Se vuelve al calendario
        // con la disponibilidad actualizada y las sugerencias del agente.
        const requested = chosenSlot.inicio;
        showStage("calendar");
        if (result.estado === 409) {
            chosenSlot = null;
            await loadSlots();
            renderSlots();
            updateSummary();
            showError("Ese horario se acaba de ocupar.");
            await showSuggestions(requested);
        } else {
            showError(api.mensajeError(result, "No se pudo reservar la cita."));
        }
    }

    /* ==========================================
       CARGA DEL SERVICIO
       ========================================== */

    function fillService() {
        const category = api.clave(service.categoria.nombre);
        photo = photos[category] || photos.otro;
        const price = api.colones(service.precio);

        $("breadcrumb-category").textContent = service.categoria.nombre;
        $("breadcrumb-service").textContent = service.nombre;
        $("booking-category").textContent = service.categoria.nombre.toUpperCase();
        $("booking-service-title").textContent = service.nombre;
        $("booking-duration").textContent = "◷ " + service.duracion_minutos + " min";
        $("booking-price").textContent = "▤ " + price;
        $("booking-mobile-price").textContent = price;
        $("booking-description").textContent = service.descripcion;
        $("booking-extra").textContent = "✓ Atención personalizada";
        $("summary-service").textContent = service.nombre;
        $("summary-price").textContent = price;
        $("booking-photo").src = photo;

        const list = $("booking-includes-list");
        list.replaceChildren();
        const includes = [
            "Evaluación del servicio y asesoría personalizada",
            "Atención profesional según tus necesidades",
            "Duración aproximada: " + service.duracion_minutos + " minutos"
        ];
        for (const statement of includes) {
            const li = document.createElement("li");
            li.textContent = statement;
            list.append(li);
        }
    }

    /* ==========================================
       EVENTOS
       ========================================== */

    document.querySelectorAll("[data-photo]").forEach(button => {
        button.addEventListener("click", () => {
            $("booking-photo").src = galleryPhotos[Number(button.dataset.photo)] || photo;
            document.querySelectorAll("[data-photo]").forEach(other => {
                other.classList.toggle("is-selected", other === button);
            });
        });
    });

    $("booking-prev-month").addEventListener("click", () => {
        month = new Date(month.getFullYear(), month.getMonth() - 1, 1);
        calendar();
    });
    $("booking-next-month").addEventListener("click", () => {
        month = new Date(month.getFullYear(), month.getMonth() + 1, 1);
        calendar();
    });
    $("booking-open-calendar").addEventListener("click", () => showStage("calendar"));
    $("booking-back-calendar").addEventListener("click", () => showStage("detail"));
    $("booking-to-review").addEventListener("click", () => {
        if (!(chosenDate && chosenSlot)) return;
        $("review-photo").src = photo;
        $("review-name").textContent = service.nombre;
        $("review-meta").textContent = service.duracion_minutos + " min · " + api.colones(service.precio);
        $("review-date").textContent = api.fechaLarga(chosenSlot.inicio);
        $("review-time").textContent = api.hora(chosenSlot.inicio);
        $("review-total").textContent = api.colones(service.precio);
        showStage("review");
    });
    $("booking-back-review").addEventListener("click", () => showStage("calendar"));
    $("booking-confirm").addEventListener("click", confirm);
    $("booking-restart").addEventListener("click", () => {
        chosenSlot = null;
        chosenDate = null;
        slots = [];
        month = new Date(today.getFullYear(), today.getMonth(), 1);
        calendar();
        renderSlots();
        updateSummary();
        showStage("calendar");
    });

    /* ==========================================
       INICIALIZACIÓN
       ========================================== */

    async function start() {
        const result = await api.solicitar("GET", "/servicios/" + serviceId);
        if (!result.ok) {
            window.location.replace("/servicios/");
            return;
        }
        service = result.datos;
        fillService();
        calendar();
        renderSlots();
        updateSummary();
        showStage("calendar");
        mount.dataset.mobileStep = "detail";
    }

    start();
})();
