
/* ==========================================
   SILKROAD ESTÉTICA - RESERVAR CITA

   Reserva de demostración.
   No consulta disponibilidad real.
   No registra ni confirma citas en el backend.
   ========================================== */

(() => {
    "use strict";

    const mount = document.querySelector(".booking-page");

    if (!mount) return;

    const $ = (id) => document.getElementById(id);

    /* ==========================================
       IMÁGENES DE DEMOSTRACIÓN
       ========================================== */

    const photos = [
        "https://images.pexels.com/photos/3993449/pexels-photo-3993449.jpeg?auto=compress&cs=tinysrgb&w=1000",
        "https://images.pexels.com/photos/3985360/pexels-photo-3985360.jpeg?auto=compress&cs=tinysrgb&w=1000",
        "https://images.pexels.com/photos/3993443/pexels-photo-3993443.jpeg?auto=compress&cs=tinysrgb&w=1000"
    ];

    /* ==========================================
       SERVICIOS

       Los IDs 0-23 coinciden con servicios.js.
       Los IDs 24 y 25 corresponden a Inicio.
       ========================================== */

    const records = [
        ["Microblading", "cejas", "Diseño pelo a pelo con pigmento semipermanente.", 120, 85000, 0],
        ["Retoque de microblading", "cejas", "Repaso del pigmento a los 30 días de sesión.", 60, 35000, 0],
        ["Laminado de cejas", "cejas", "Peinado y fijación para cejas más definidas.", 60, 22000, 0],
        ["Diseño con hilo", "cejas", "Forma según tu rostro con hilo de algodón.", 60, 15000, 0],
        ["Tinte de cejas", "cejas", "Color uniforme que dura de 3 a 4 semanas.", 60, 12000, 0],
        ["Microshading", "cejas", "Efecto polvo para un acabado más definido.", 120, 90000, 0],

        ["Corte y peinado", "cabello", "Corte personalizado con acabado profesional.", 60, 18000, 2],
        ["Coloración completa", "cabello", "Color y tratamiento según tu cabello.", 150, 45000, 2],
        ["Alisado", "cabello", "Tratamiento para un cabello más suave.", 180, 65000, 2],
        ["Hidratación capilar", "cabello", "Nutrición intensa y brillo.", 60, 25000, 2],

        ["Depilación de piernas", "depilacion", "Sesión de depilación con cuidado de piel.", 60, 28000, 1],
        ["Depilación de axilas", "depilacion", "Sesión rápida y confortable.", 30, 15000, 1],
        ["Depilación facial", "depilacion", "Cuidado delicado de zonas faciales.", 30, 18000, 1],
        ["Depilación de brazos", "depilacion", "Sesión completa para brazos.", 45, 22000, 1],

        ["Masaje relajante", "masajes", "Presión media con aceites tibios.", 60, 28000, 1],
        ["Masaje descontracturante", "masajes", "Ayuda a aliviar la tensión muscular.", 90, 35000, 1],
        ["Masaje con piedras", "masajes", "Relajación con piedras calientes.", 90, 38000, 1],
        ["Masaje de espalda", "masajes", "Sesión centrada en espalda y cuello.", 45, 22000, 1],

        ["Limpieza facial profunda", "facial", "Exfoliación, extracción y mascarilla.", 75, 32000, 1],
        ["Hidratación facial", "facial", "Tratamiento hidratante personalizado.", 60, 27000, 1],
        ["Facial revitalizante", "facial", "Recuperá luminosidad y suavidad.", 90, 40000, 1],
        ["Tratamiento anti-edad", "facial", "Cuidado facial de efecto reafirmante.", 90, 45000, 1],

        ["Envoltura de arcilla", "corporal", "Tratamiento reafirmante para la piel.", 90, 38000, 1],
        ["Exfoliación corporal", "corporal", "Renovación y suavidad de la piel.", 60, 30000, 1],

        // Servicios adicionales destacados en Inicio.

        ["Corte, color y peinado", "cabello", "Asesoría de estilo, lavado, corte o color y peinado personalizado.", 60, 18000, 2],
        ["Depilación láser", "depilacion", "Valoración de la piel, sesión de depilación láser y recomendaciones posteriores.", 30, 25000, 1]
    ];

    const names = {
        cejas: "Cejas",
        cabello: "Cabello",
        depilacion: "Depilación",
        masajes: "Masajes",
        facial: "Facial",
        corporal: "Corporal"
    };

    /* ==========================================
       OBTENER SERVICIO DESDE LA URL
       ========================================== */

    const param = new URLSearchParams(
        window.location.search
    ).get("servicio");

    const index = param === null ? 0 : Number(param);

    const item =
        Number.isInteger(index) &&
        index >= 0 &&
        index < records.length
            ? records[index]
            : records[0];

    const [
        name,
        category,
        description,
        duration,
        price,
        photoIndex
    ] = item;

    const money = (amount) =>
        "₡" + amount.toLocaleString("es-CR").replace(/\./g, " ");

    /* ==========================================
       FECHAS Y HORARIOS
       ========================================== */

    const dateFormatter = new Intl.DateTimeFormat("es-CR", {
        day: "numeric",
        month: "long",
        year: "numeric",
        timeZone: "America/Costa_Rica"
    });

    const today = new Date();
    today.setHours(0, 0, 0, 0);

    let month = new Date(
        today.getFullYear(),
        today.getMonth(),
        1
    );

    let chosenDate = null;
    let chosenTime = null;
    let stage = "detail";

    // Horarios únicamente demostrativos.

    const timeOptions = [
        { t: "8:00 a. m.", full: true },
        { t: "10:00 a. m.", full: true },
        { t: "12:00 p. m.", full: true },
        { t: "1:00 p. m.", full: false },
        { t: "3:00 p. m.", full: false },
        { t: "5:00 p. m.", full: false }
    ];

    /* ==========================================
       FUNCIONES AUXILIARES DE FECHA
       ========================================== */

    const dayKey = (date) => [
        date.getFullYear(),
        String(date.getMonth() + 1).padStart(2, "0"),
        String(date.getDate()).padStart(2, "0")
    ].join("-");

    const weekday = (date) =>
        new Intl.DateTimeFormat("es-CR", {
            weekday: "long"
        }).format(date);

    const prettyDate = (date) =>
        date ? dateFormatter.format(date) : "Por elegir";

    const labelDate = (date) => {
        if (!date) {
            return "Elegí un día";
        }

        const monthName = new Intl.DateTimeFormat("es-CR", {
            month: "long"
        }).format(date);

        return (
            weekday(date) + " " +
            date.getDate() + " de " +
            monthName
        );
    };

    /* ==========================================
       FECHAS MÓVILES
       ========================================== */

    function mobileDays() {
        const container = $("booking-mobile-days");

        container.replaceChildren();

        for (let offset = 0; offset < 5; offset++) {
            const date = new Date(today);

            date.setDate(today.getDate() + offset);

            const button = document.createElement("button");
            button.type = "button";

            const dayName = new Intl.DateTimeFormat("es-CR", {
                weekday: "short"
            }).format(date);

            button.innerHTML = `
                <span>${dayName}</span>
                <strong>${date.getDate()}</strong>
            `;

            button.classList.toggle(
                "is-selected",
                !!chosenDate &&
                dayKey(date) === dayKey(chosenDate)
            );

            button.addEventListener("click", () => {
                pickDate(date);
            });

            container.append(button);
        }
    }

    /* ==========================================
       CALENDARIO DE ESCRITORIO
       ========================================== */

    function calendar() {
        const title = new Intl.DateTimeFormat("es-CR", {
            month: "long",
            year: "numeric"
        }).format(month);

        $("booking-month-title").textContent =
            title[0].toUpperCase() + title.slice(1);

        $("booking-prev-month").disabled =
            month.getFullYear() === today.getFullYear() &&
            month.getMonth() === today.getMonth();

        const grid = $("booking-calendar");

        grid.replaceChildren();

        const first = (
            new Date(
                month.getFullYear(),
                month.getMonth(),
                1
            ).getDay() + 6
        ) % 7;

        for (let i = 0; i < first; i++) {
            grid.append(document.createElement("span"));
        }

        const count = new Date(
            month.getFullYear(),
            month.getMonth() + 1,
            0
        ).getDate();

        for (let day = 1; day <= count; day++) {
            const date = new Date(
                month.getFullYear(),
                month.getMonth(),
                day
            );

            const button = document.createElement("button");

            button.type = "button";
            button.textContent = String(day);
            button.disabled = date < today;

            button.classList.toggle(
                "is-today",
                dayKey(date) === dayKey(today)
            );

            button.classList.toggle(
                "is-selected",
                !!chosenDate &&
                dayKey(date) === dayKey(chosenDate)
            );

            button.setAttribute(
                "aria-label",
                prettyDate(date)
            );

            if (
                chosenDate &&
                dayKey(date) === dayKey(chosenDate)
            ) {
                button.setAttribute("aria-pressed", "true");
            }

            button.addEventListener("click", () => {
                pickDate(date);
            });

            grid.append(button);
        }

        mobileDays();
    }

    /* ==========================================
       SELECCIÓN DE FECHA Y HORA
       ========================================== */

    function pickDate(date) {
        chosenDate = new Date(date);
        chosenTime = null;

        month = new Date(
            date.getFullYear(),
            date.getMonth(),
            1
        );

        $("booking-suggestions").hidden = true;

        calendar();
        renderSlots();
        updateSummary();
    }

    function chooseTime(time) {
        chosenTime = time;

        $("booking-suggestions").hidden = true;

        renderSlots();
        updateSummary();
    }

    /* ==========================================
       HORARIOS
       ========================================== */

    function renderSlots() {
        const container = $("booking-slots");

        container.replaceChildren();

        $("booking-selected-day-label").textContent =
            labelDate(chosenDate);

        for (const option of timeOptions) {
            const button = document.createElement("button");

            button.type = "button";

            button.innerHTML = `
                ${option.t}
                <span>
                    ${option.full ? "Ocupado" : "Ejemplo"}
                </span>
            `;

            button.classList.toggle(
                "is-full",
                option.full
            );

            button.classList.toggle(
                "is-selected",
                chosenTime === option.t
            );

            button.disabled = !chosenDate;

            button.addEventListener("click", () => {
                if (option.full) {
                    showSuggestions();
                    return;
                }

                chooseTime(option.t);
            });

            container.append(button);
        }
    }

    /* ==========================================
       SUGERENCIAS DE HORARIOS
       ========================================== */

    function showSuggestions() {
        const box = $("booking-suggestions");

        box.hidden = false;

        const list = $("booking-suggestions-list");

        list.replaceChildren();

        const suggested = timeOptions
            .filter((option) => !option.full)
            .slice(0, 3);

        for (const time of suggested) {
            const button = document.createElement("button");

            button.type = "button";
            button.textContent = time.t + " · Sugerido";

            button.addEventListener("click", () => {
                chooseTime(time.t);
            });

            list.append(button);
        }
    }

    /* ==========================================
       RESUMEN DE RESERVA
       ========================================== */

    function updateSummary() {
        $("summary-date").textContent =
            prettyDate(chosenDate);

        $("summary-time").textContent =
            chosenTime || "Por elegir";

        $("booking-to-review").disabled =
            !(chosenDate && chosenTime);
    }

    /* ==========================================
       NAVEGACIÓN ENTRE ETAPAS
       ========================================== */

    function showStage(next) {
        stage = next;

        mount.dataset.mobileStep = next;

        document.querySelectorAll(".booking-stage").forEach(
            (section) => {
                const current = section.dataset.stage;

                if (current === "detail") {
                    // El detalle permanece visible en desktop.
                    section.hidden = false;
                } else {
                    section.hidden = current !== next;
                }
            }
        );

        const detail = document.querySelector(
            '[data-stage="detail"]'
        );

        detail.hidden = next === "confirmed";

        if (next === "detail") {
            $("booking-to-review").disabled =
                !(chosenDate && chosenTime);
        }

        window.scrollTo({
            top: 0,
            behavior: "instant"
        });
    }

    /* ==========================================
       MOSTRAR DATOS DEL SERVICIO
       ========================================== */

    $("breadcrumb-category").textContent =
        names[category];

    $("breadcrumb-service").textContent =
        name;

    $("booking-category").textContent =
        names[category].toUpperCase();

    $("booking-service-title").textContent =
        name;

    $("booking-duration").textContent =
        "◷ " + duration + " min";

    $("booking-price").textContent =
        "▤ " + money(price);

    $("booking-mobile-price").textContent =
        money(price);

    $("booking-description").textContent =
        description;

    $("booking-extra").textContent =
        category === "cejas" && index === 0
            ? "▣ Retoque incluido a 30 días"
            : "✓ Atención personalizada";

    $("summary-service").textContent = name;

    $("summary-price").textContent = money(price);

    $("booking-photo").src = photos[photoIndex];

    /* ==========================================
       QUÉ INCLUYE EL SERVICIO
       ========================================== */

    const includes = index === 0
        ? [
            "Diagnóstico de forma y color según tu rostro",
            "Diseño previo con lápiz para tu aprobación",
            "Anestesia tópica para mayor comodidad",
            "Retoque a los 30 días sin costo adicional"
        ]
        : [
            "Evaluación del servicio y asesoría personalizada",
            "Atención profesional según tus necesidades"
        ];

    $("booking-includes-list").replaceChildren();

    for (const statement of includes) {
        const li = document.createElement("li");

        li.textContent = statement;

        $("booking-includes-list").append(li);
    }

    /* ==========================================
       GALERÍA DE FOTOGRAFÍAS
       ========================================== */

    document.querySelectorAll("[data-photo]").forEach((button) => {
        button.addEventListener("click", () => {
            $("booking-photo").src =
                photos[Number(button.dataset.photo)];

            document.querySelectorAll("[data-photo]").forEach(
                (other) => {
                    other.classList.toggle(
                        "is-selected",
                        other === button
                    );
                }
            );
        });
    });

    /* ==========================================
       NAVEGACIÓN DEL CALENDARIO
       ========================================== */

    $("booking-prev-month").addEventListener("click", () => {
        month = new Date(
            month.getFullYear(),
            month.getMonth() - 1,
            1
        );

        calendar();
    });

    $("booking-next-month").addEventListener("click", () => {
        month = new Date(
            month.getFullYear(),
            month.getMonth() + 1,
            1
        );

        calendar();
    });

    /* ==========================================
       BOTONES ENTRE ETAPAS
       ========================================== */

    $("booking-open-calendar").addEventListener("click", () => {
        showStage("calendar");
    });

    $("booking-back-calendar").addEventListener("click", () => {
        showStage("detail");
    });

    $("booking-to-review").addEventListener("click", () => {
        if (!(chosenDate && chosenTime)) {
            return;
        }

        $("review-photo").src = photos[photoIndex];

        $("review-name").textContent = name;

        $("review-meta").textContent =
            duration + " min · " + money(price);

        $("review-date").textContent =
            prettyDate(chosenDate);

        $("review-time").textContent =
            chosenTime;

        $("review-total").textContent =
            money(price);

        showStage("review");
    });

    $("booking-back-review").addEventListener("click", () => {
        showStage("calendar");
    });

    /* ==========================================
       CONFIRMACIÓN DEMOSTRATIVA
       ========================================== */

    $("booking-confirm").addEventListener("click", () => {
        // Esta acción no registra ninguna cita real.

        $("confirmed-service").textContent = name;

        $("confirmed-date").textContent =
            prettyDate(chosenDate);

        $("confirmed-time").textContent =
            chosenTime;

        $("confirmed-price").textContent =
            money(price);

        showStage("confirmed");
    });

    /* ==========================================
       REINICIAR RESERVA
       ========================================== */

    $("booking-restart").addEventListener("click", () => {
        chosenTime = null;
        chosenDate = null;

        month = new Date(
            today.getFullYear(),
            today.getMonth(),
            1
        );

        calendar();
        renderSlots();
        updateSummary();

        showStage("detail");
    });

    /* ==========================================
       INICIALIZACIÓN
       ========================================== */

    calendar();
    renderSlots();
    updateSummary();

    // En escritorio aparece el calendario a la derecha.
    showStage("calendar");

    // En móvil se inicia en el detalle del servicio.
    mount.dataset.mobileStep = "detail";
})();
