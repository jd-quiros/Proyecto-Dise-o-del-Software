
document.addEventListener("DOMContentLoaded", () => {
    const menuToggle = document.getElementById("menu-toggle");
    const mainNav = document.getElementById("main-nav");

    if (!menuToggle || !mainNav) {
        return;
    }

    function closeMenu() {
        mainNav.classList.remove("is-open");
        menuToggle.setAttribute("aria-expanded", "false");
        menuToggle.setAttribute("aria-label", "Abrir menú");
    }

    function openMenu() {
        mainNav.classList.add("is-open");
        menuToggle.setAttribute("aria-expanded", "true");
        menuToggle.setAttribute("aria-label", "Cerrar menú");
    }

    menuToggle.addEventListener("click", () => {
        const isOpen = mainNav.classList.contains("is-open");

        if (isOpen) {
            closeMenu();
        } else {
            openMenu();
        }
    });

    mainNav.querySelectorAll("a").forEach((link) => {
        link.addEventListener("click", closeMenu);
    });

    document.addEventListener("keydown", (event) => {
        if (event.key === "Escape") {
            closeMenu();
        }
    });

    document.addEventListener("click", (event) => {
        if (
            !mainNav.contains(event.target) &&
            !menuToggle.contains(event.target)
        ) {
            closeMenu();
        }
    });

    window.addEventListener("resize", () => {
        if (window.innerWidth > 950) {
            closeMenu();
        }
    });
});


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

    // Actualizar el filtro activo
    function setActiveCategory(category) {
        categorySelect.value = category;

        filterChips.forEach((chip) => {
            const isActive = chip.dataset.category === category;

            chip.classList.toggle("active", isActive);
            chip.setAttribute("aria-pressed", String(isActive));

            // Mostrar el check solamente en "Todos" cuando esté activo
            const check = chip.querySelector(".filter-check");
            if (check) {
                check.hidden = !isActive;
            }
        });
    }

    // Seleccionar categoría desde los filtros rápidos
    filterChips.forEach((chip) => {
        chip.addEventListener("click", () => {
            setActiveCategory(chip.dataset.category);

            if (searchFeedback) {
                searchFeedback.hidden = true;
            }
        });
    });

    // Sincronizar cuando cambia el selector
    categorySelect.addEventListener("change", () => {
        setActiveCategory(categorySelect.value);

        if (searchFeedback) {
            searchFeedback.hidden = true;
        }
    });

    // Buscar (comportamiento temporal de frontend)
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

        // Cuando conectemos el catálogo de Django,
        // aquí podremos mostrar los resultados reales.
    });

    // Estado inicial
    setActiveCategory(categorySelect.value);
});


/* ==========================================
   DETALLES DE TRATAMIENTOS
   Comportamiento temporal de frontend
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

    // Contador provisional: comienza en 0.
    // No representa todavía el carrito real del backend.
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
