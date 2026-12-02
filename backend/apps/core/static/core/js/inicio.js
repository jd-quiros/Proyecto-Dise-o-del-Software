
/* ==========================================
   SILKROAD ESTÉTICA - INICIO
   ========================================== */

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
        const params = new URLSearchParams();

        if (query) {
            params.set("q", query);
        }

        if (category && category !== "todos") {
            params.set("categoria", category);
        }

        const filters = params.toString();

        window.location.assign(
            "/servicios/" + (filters ? "?" + filters : "")
        );
    });

    setActiveCategory(categorySelect.value);
});


/* ==========================================
   DETALLES DE TRATAMIENTOS
   Llevan al catálogo de servicios filtrado por la categoría.
   ========================================== */

document.addEventListener("DOMContentLoaded", function () {
    const botones = document.querySelectorAll(".treatment-detail-btn");
    for (const boton of botones) {
        boton.addEventListener("click", function () {
            location.href = "/servicios/?categoria=" + encodeURIComponent(boton.dataset.treatment);
        });
    }
});


/* ==========================================
   CARRITO
   El carrito del visitante vive en localStorage con la forma
   { id_producto: cantidad }, igual que en tienda.js y carrito.js.
   Este archivo se carga en todas las páginas, así que aquí se
   actualiza el contador del encabezado con el contenido real.
   ========================================== */

const claveCarrito = "silkroad-cart";

function leerCarrito() {
    try {
        const datos = JSON.parse(localStorage.getItem(claveCarrito) || "{}");
        if (datos && typeof datos === "object" && !Array.isArray(datos)) {
            return datos;
        }
    } catch (error) {
        // Carrito dañado o sin localStorage: se trata como vacío.
    }
    return {};
}

function contarCarrito() {
    const carrito = leerCarrito();
    let total = 0;
    for (const id in carrito) {
        const cantidad = Number(carrito[id]);
        if (Number.isFinite(cantidad) && cantidad > 0) {
            total = total + cantidad;
        }
    }
    return total;
}

function actualizarContadorCarrito() {
    const total = String(contarCarrito());
    for (const contador of document.querySelectorAll(".cart-count")) {
        contador.textContent = total;
    }
}

document.addEventListener("DOMContentLoaded", function () {
    actualizarContadorCarrito();

    const botones = document.querySelectorAll(".home-care-add-button:not(:disabled)");
    const mensaje = document.getElementById("home-care-feedback");
    if (!botones.length) {
        return;
    }

    let productos = null;

    async function buscarProducto(sku) {
        if (productos === null) {
            const respuesta = await fetch("/api/v1/productos?page_size=100");
            if (!respuesta.ok) {
                return null;
            }
            productos = (await respuesta.json()).resultados;
        }
        for (const producto of productos) {
            if (producto.sku === sku) {
                return producto;
            }
        }
        return null;
    }

    function avisar(texto) {
        if (mensaje) {
            mensaje.textContent = texto;
        }
    }

    for (const boton of botones) {
        boton.addEventListener("click", async function () {
            boton.disabled = true;
            const producto = await buscarProducto(boton.dataset.sku);
            boton.disabled = false;
            if (!producto) {
                avisar("No pudimos agregar el producto. Probá desde la tienda.");
                return;
            }
            if (!producto.disponible) {
                avisar(producto.nombre + " está agotado por ahora.");
                return;
            }
            const carrito = leerCarrito();
            carrito[producto.id] = (Number(carrito[producto.id]) || 0) + 1;
            try {
                localStorage.setItem(claveCarrito, JSON.stringify(carrito));
            } catch (error) {
                avisar("Tu navegador no permite guardar el carrito.");
                return;
            }
            actualizarContadorCarrito();
            avisar(producto.nombre + " se agregó al carrito.");
        });
    }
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
        console.warn(
            "SilkRoad: faltan elementos del menú lateral."
        );
        return;
    }

    if (menu.dataset.inicializado === "true") {
        return;
    }

    menu.dataset.inicializado = "true";

    let focoAnterior = null;

    const inicialmenteAbierto =
        menu.classList.contains("is-open");

    menu.inert = !inicialmenteAbierto;

    menu.setAttribute(
        "aria-hidden",
        String(!inicialmenteAbierto)
    );

    boton.setAttribute(
        "aria-expanded",
        String(inicialmenteAbierto)
    );

    function abrirMenu() {
        if (menu.classList.contains("is-open")) {
            return;
        }

        focoAnterior = document.activeElement;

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
}


/* ==========================================
   MODO OSCURO SILKROAD
   ========================================== */

function inicializarModoOscuro() {
    const interruptorMovil =
        document.getElementById("mobile-dark-mode");

    const botonEscritorio =
        document.getElementById("desktop-dark-mode");

    function aplicarModoOscuro(activar) {
        document.documentElement.classList.toggle(
            "dark-mode",
            activar
        );

        localStorage.setItem(
            "silkroad-theme",
            activar ? "dark" : "light"
        );

        if (interruptorMovil) {
            interruptorMovil.checked = activar;
        }

        if (botonEscritorio) {
            botonEscritorio.setAttribute(
                "aria-pressed",
                String(activar)
            );

            botonEscritorio.setAttribute(
                "aria-label",
                activar
                    ? "Activar modo claro"
                    : "Activar modo oscuro"
            );

            botonEscritorio.title = activar
                ? "Activar modo claro"
                : "Activar modo oscuro";
        }
    }

    const modoOscuroActivo =
        localStorage.getItem("silkroad-theme") === "dark";

    aplicarModoOscuro(modoOscuroActivo);

    if (interruptorMovil) {
        interruptorMovil.addEventListener("change", () => {
            aplicarModoOscuro(interruptorMovil.checked);
        });
    }

    if (botonEscritorio) {
        botonEscritorio.addEventListener("click", () => {
            const activar =
                !document.documentElement.classList.contains(
                    "dark-mode"
                );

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
