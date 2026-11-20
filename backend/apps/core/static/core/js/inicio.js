
/* ==========================================
   BUSCADOR DE SERVICIOS
   ========================================== */

document.addEventListener("DOMContentLoaded", () => {
    const searchForm = document.getElementById("service-search-form");
    const searchInput = document.getElementById("service-query");
    const categorySelect = document.getElementById("service-category");
    const filterChips = document.querySelectorAll(".filter-chip");
    const searchFeedback = document.getElementById("search-feedback");

    if (!searchForm || !searchInput || !categorySelect) {
        return;
    }

    function setActiveCategory(category) {
        categorySelect.value = category;

        filterChips.forEach((chip) => {
            const isActive = chip.dataset.category === category;

            chip.classList.toggle("active", isActive);
            chip.setAttribute("aria-pressed", String(isActive));

            const check = chip.querySelector(".filter-check");

            if (check) {
                check.hidden = !isActive;
            }
        });
    }

    filterChips.forEach((chip) => {
        chip.addEventListener("click", () => {
            setActiveCategory(chip.dataset.category);

            if (searchFeedback) {
                searchFeedback.hidden = true;
            }
        });
    });

    categorySelect.addEventListener("change", () => {
        setActiveCategory(categorySelect.value);

        if (searchFeedback) {
            searchFeedback.hidden = true;
        }
    });

    searchForm.addEventListener("submit", (event) => {
        event.preventDefault();

        const query = searchInput.value.trim();
        const category = categorySelect.value;

        const categoryName =
            categorySelect.options[categorySelect.selectedIndex].text;

        let message = "";

        if (query && category !== "todos") {
            message = `Búsqueda: "${query}" en ${categoryName}.`;
        } else if (query) {
            message = `Búsqueda: "${query}" en todas las categorías.`;
        } else if (category !== "todos") {
            message = `Mostrando la categoría: ${categoryName}.`;
        } else {
            message = "Mostrando todos los servicios.";
        }

        if (searchFeedback) {
            searchFeedback.textContent = message;
            searchFeedback.hidden = false;
        }
    });

    setActiveCategory(categorySelect.value);
});


/* ==========================================
   DETALLES DE TRATAMIENTOS
   ========================================== */

document.addEventListener("DOMContentLoaded", () => {
    const detailButtons = document.querySelectorAll(
        ".treatment-detail-btn"
    );

    detailButtons.forEach((button) => {
        button.addEventListener("click", () => {
            const treatment = button.dataset.treatment;

            const details = {
                cejas: "Microblading y diseño de cejas",
                cabello: "Corte, color y peinado",
                depilacion: "Depilación láser"
            };

            const treatmentName = details[treatment];

            if (treatmentName) {
                alert(
                    `Próximamente podrás consultar todos los detalles de: ${treatmentName}.`
                );
            }
        });
    });
});


/* ==========================================
   CARRITO DE DEMOSTRACIÓN
   ========================================== */

document.addEventListener("DOMContentLoaded", () => {
    const addButtons = document.querySelectorAll(
        ".home-care-add-button:not(:disabled)"
    );

    const cartCount = document.querySelector(".cart-count");
    const feedback = document.getElementById("home-care-feedback");

    let demoCartCount = 0;

    if (cartCount) {
        cartCount.textContent = String(demoCartCount);
    }

    addButtons.forEach((button) => {
        button.addEventListener("click", () => {
            const productName = button.dataset.product;

            demoCartCount += 1;

            if (cartCount) {
                cartCount.textContent = String(demoCartCount);
            }

            if (feedback) {
                feedback.textContent =
                    `${productName} agregado al carrito de demostración.`;
            }
        });
    });
});


/* ==========================================
   MENÚ LATERAL SILKROAD
   ========================================== */

function inicializarMenuLateral() {
    const boton = document.getElementById("mobile-menu-toggle");
    const menu = document.getElementById("mobile-side-menu");
    const fondo = document.getElementById("mobile-menu-overlay");
    const cerrar = document.getElementById("mobile-menu-close");

    if (!boton || !menu || !fondo || !cerrar) {
        console.warn("SilkRoad: faltan elementos del menú lateral.");
        return;
    }

    // Evitar registrar eventos duplicados.
    if (menu.dataset.inicializado === "true") {
        return;
    }

    menu.dataset.inicializado = "true";

    let focoAnterior = null;

    const inicialmenteAbierto = menu.classList.contains("is-open");

    menu.inert = !inicialmenteAbierto;
    menu.setAttribute("aria-hidden", String(!inicialmenteAbierto));
    boton.setAttribute("aria-expanded", String(inicialmenteAbierto));

    function abrirMenu() {
        if (menu.classList.contains("is-open")) {
            return;
        }

        focoAnterior = document.activeElement;

        // Habilitar el menú antes de mover el foco.
        menu.inert = false;
        menu.setAttribute("aria-hidden", "false");

        menu.classList.add("is-open");
        fondo.classList.add("is-open");

        document.body.classList.add("mobile-menu-open");
        boton.setAttribute("aria-expanded", "true");

        cerrar.focus();
    }

    function cerrarMenu() {
        if (!menu.classList.contains("is-open")) {
            return;
        }

        // Devolver el foco antes de ocultar el menú.
        const destinoFoco =
            focoAnterior && focoAnterior.isConnected
                ? focoAnterior
                : boton;

        if (menu.contains(document.activeElement)) {
            if (menu.contains(destinoFoco)) {
                boton.focus();
            } else {
                destinoFoco.focus();
            }
        }

        menu.classList.remove("is-open");
        fondo.classList.remove("is-open");

        document.body.classList.remove("mobile-menu-open");
        boton.setAttribute("aria-expanded", "false");

        menu.setAttribute("aria-hidden", "true");
        menu.inert = true;

        focoAnterior = null;
    }

    boton.addEventListener("click", () => {
        if (menu.classList.contains("is-open")) {
            cerrarMenu();
        } else {
            abrirMenu();
        }
    });

    cerrar.addEventListener("click", cerrarMenu);
    fondo.addEventListener("click", cerrarMenu);

    document.addEventListener("keydown", (evento) => {
        if (
            evento.key === "Escape" &&
            menu.classList.contains("is-open")
        ) {
            cerrarMenu();
        }
    });

    menu.querySelectorAll(".mobile-menu-link").forEach((enlace) => {
        enlace.addEventListener("click", cerrarMenu);
    });

    console.log("SilkRoad: menú lateral inicializado correctamente.");
}


/* ==========================================
   MODO OSCURO SILKROAD
   Una misma preferencia para escritorio y móvil
   ========================================== */

function inicializarModoOscuro() {
    const interruptorMovil = document.getElementById("mobile-dark-mode");
    const botonEscritorio = document.getElementById("desktop-dark-mode");

    function aplicarModoOscuro(activar) {
        document.documentElement.classList.toggle("dark-mode", activar);

        localStorage.setItem(
            "silkroad-theme",
            activar ? "dark" : "light"
        );

        // Sincronizar interruptor móvil.
        if (interruptorMovil) {
            interruptorMovil.checked = activar;
        }

        // Sincronizar botón de escritorio.
        if (botonEscritorio) {
            botonEscritorio.setAttribute(
                "aria-pressed",
                String(activar)
            );

            botonEscritorio.setAttribute(
                "aria-label",
                activar ? "Activar modo claro" : "Activar modo oscuro"
            );

            botonEscritorio.title = activar
                ? "Activar modo claro"
                : "Activar modo oscuro";
        }
    }

    // Recuperar preferencia guardada.
    const modoOscuroActivo =
        localStorage.getItem("silkroad-theme") === "dark";

    aplicarModoOscuro(modoOscuroActivo);

    // Cambio desde el menú móvil.
    if (interruptorMovil) {
        interruptorMovil.addEventListener("change", () => {
            aplicarModoOscuro(interruptorMovil.checked);
        });
    }

    // Cambio desde el botón desktop.
    if (botonEscritorio) {
        botonEscritorio.addEventListener("click", () => {
            const activar =
                !document.documentElement.classList.contains("dark-mode");

            aplicarModoOscuro(activar);
        });
    }
}


/* ==========================================
   INICIALIZACIÓN GENERAL
   ========================================== */

function inicializarSilkRoad() {
    inicializarMenuLateral();
    inicializarModoOscuro();
}

if (document.readyState === "loading") {
    document.addEventListener(
        "DOMContentLoaded",
        inicializarSilkRoad,
        { once: true }
    );
} else {
    inicializarSilkRoad();
}
