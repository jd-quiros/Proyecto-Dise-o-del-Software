
/* ==========================================
   SILKROAD ESTÉTICA - CATÁLOGO DE SERVICIOS

   Datos desde la API del backend.
   Buscador conectado con Inicio.
   ========================================== */

document.addEventListener("DOMContentLoaded", () => {
    const categorias = {
        cejas: "Cejas",
        cabello: "Cabello",
        depilacion: "Depilación",
        masajes: "Masajes",
        facial: "Facial",
        corporal: "Corporal"
    };

    /* ==========================================
       IMÁGENES TEMPORALES
       ========================================== */

    const imgCejas =
        "https://images.pexels.com/photos/3993449/pexels-photo-3993449.jpeg?auto=compress&cs=tinysrgb&w=800";

    const imgCabello =
        "https://images.pexels.com/photos/3993443/pexels-photo-3993443.jpeg?auto=compress&cs=tinysrgb&w=800";

    const imgFacial =
        "https://images.pexels.com/photos/3985360/pexels-photo-3985360.jpeg?auto=compress&cs=tinysrgb&w=800";

    /* ==========================================
       SERVICIOS
       ========================================== */

    /* Los servicios vienen de la API (GET /api/v1/servicios).
       La imagen se elige según la categoría porque el modelo de datos
       no guarda imagen para los servicios. */

    const imagenPorCategoria = {
        cejas: imgCejas,
        cabello: imgCabello
    };

    let servicios = [];

    async function cargarServicios() {
        const resultado = await window.SilkRoadAPI.solicitar("GET", "/servicios?page_size=100");
        const lista = [];
        if (resultado.ok) {
            for (const item of resultado.datos.resultados) {
                const categoria = window.SilkRoadAPI.clave(item.categoria.nombre);
                lista.push({
                    id: item.id,
                    nombre: item.nombre,
                    categoria: categoria,
                    descripcion: item.descripcion,
                    duracion: item.duracion_minutos,
                    precio: Number(item.precio),
                    imagen: imagenPorCategoria[categoria] || imgFacial
                });
            }
        }
        servicios = lista;
    }

    /* ==========================================
       ELEMENTOS DEL HTML
       ========================================== */

    const grid = document.getElementById("catalog-grid");

    if (!grid) return;

    const panel = document.getElementById("catalog-filter-panel");
    const search = document.getElementById("catalog-search");
    const sort = document.getElementById("catalog-sort");
    const priceMin = document.getElementById("catalog-price-min");
    const priceMax = document.getElementById("catalog-price-max");
    const activeFilters = document.getElementById("catalog-active-filters");
    const pagination = document.getElementById("catalog-pagination");

    const mobileCategories = [
        ...document.querySelectorAll("[data-mobile-category]")
    ];

    const boxes = [
        ...panel.querySelectorAll('input[type="checkbox"]')
    ];

    let pagina = 1;

    /* ==========================================
       FUNCIONES AUXILIARES
       ========================================== */

    const colones = (valor) =>
        "₡" + valor.toLocaleString("es-CR").replace(/\./g, " ");

    const selected = (name) =>
        boxes
            .filter((box) => box.name === name && box.checked)
            .map((box) => box.value);

    const durationMatches = (duration, key) => {
        if (key === "menos60") return duration < 60;

        if (key === "60a120") {
            return duration >= 60 && duration <= 120;
        }

        return duration > 120;
    };

    const normalizar = (texto) =>
        texto
            .toLowerCase()
            .normalize("NFD")
            .replace(/[\u0300-\u036f]/g, "");

    const escapeHtml = (texto) =>
        String(texto).replace(/[&<>"']/g, (caracter) => ({
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#39;"
        }[caracter]));

    /* ==========================================
       RENDERIZAR CATÁLOGO
       ========================================== */

    function render() {
        const cats = selected("categoria");
        const durations = selected("duracion");

        const min = Math.min(
            Number(priceMin.value),
            Number(priceMax.value)
        );

        const max = Math.max(
            Number(priceMin.value),
            Number(priceMax.value)
        );

        document.getElementById("price-min-output").textContent =
            colones(min);

        document.getElementById("price-max-output").textContent =
            colones(max);

        const query = normalizar(search.value.trim());

        /* FILTRAR */

        const results = servicios.filter((servicio) => {
            const coincideCategoria =
                !cats.length ||
                cats.includes(servicio.categoria);

            const coincideDuracion =
                !durations.length ||
                durations.some((duracion) =>
                    durationMatches(
                        servicio.duracion,
                        duracion
                    )
                );

            const coincidePrecio =
                servicio.precio >= min &&
                servicio.precio <= max;

            const texto = normalizar(
                servicio.nombre + " " +
                servicio.descripcion + " " +
                categorias[servicio.categoria]
            );

            return (
                coincideCategoria &&
                coincideDuracion &&
                coincidePrecio &&
                texto.includes(query)
            );
        });

        /* ORDENAMIENTO */

        if (sort.value === "precio-asc") {
            results.sort((a, b) => a.precio - b.precio);
        } else if (sort.value === "precio-desc") {
            results.sort((a, b) => b.precio - a.precio);
        } else if (sort.value === "nombre") {
            results.sort((a, b) =>
                a.nombre.localeCompare(b.nombre, "es")
            );
        }

        /* PAGINACIÓN */

        const totalPaginas = Math.max(
            1,
            Math.ceil(results.length / 6)
        );

        pagina = Math.min(pagina, totalPaginas);

        document.getElementById("catalog-result-count").textContent =
            `${results.length} ${
                results.length === 1
                    ? "resultado"
                    : "resultados"
            }`;

        document.getElementById("catalog-filter-count").textContent =
            `(${cats.length + durations.length})`;

        const mobileSortSummary = document.querySelector(
            ".catalog-mobile-sort-summary"
        );

        if (mobileSortSummary) {
            mobileSortSummary.textContent =
                " · " + sort.options[sort.selectedIndex].text;
        }

        /* FILTROS ACTIVOS */

        activeFilters.replaceChildren();

        const filtrosActivos = [
            ...cats.map((categoria) => [
                categorias[categoria],
                () => {
                    const box = boxes.find(
                        (item) =>
                            item.name === "categoria" &&
                            item.value === categoria
                    );

                    if (box) box.checked = false;

                    pagina = 1;
                    render();
                }
            ]),

            ...durations.map((duracion) => [
                {
                    menos60: "Menos de 60 min",
                    "60a120": "60 a 120 min",
                    mas120: "Más de 120 min"
                }[duracion],

                () => {
                    const box = boxes.find(
                        (item) =>
                            item.name === "duracion" &&
                            item.value === duracion
                    );

                    if (box) box.checked = false;

                    pagina = 1;
                    render();
                }
            ])
        ];

        filtrosActivos.forEach(([label, remove]) => {
            const button = document.createElement("button");

            button.type = "button";
            button.textContent = label + " ×";

            button.setAttribute(
                "aria-label",
                "Quitar filtro " + label
            );

            button.addEventListener("click", remove);

            activeFilters.append(button);
        });

        /* CATEGORÍAS MÓVILES */

        mobileCategories.forEach((button) => {
            const chosen = cats.includes(
                button.dataset.mobileCategory
            );

            button.classList.toggle("selected", chosen);

            button.setAttribute(
                "aria-pressed",
                String(chosen)
            );

            button.textContent =
                (chosen ? "✓ " : "") +
                categorias[button.dataset.mobileCategory];
        });

        /* TARJETAS DE SERVICIOS */

        const visibles = results.slice(
            (pagina - 1) * 6,
            pagina * 6
        );

        if (visibles.length) {
            grid.innerHTML = visibles.map((servicio) => `
                <article class="catalog-card">

                    <img
                        class="catalog-card-image"
                        src="${escapeHtml(servicio.imagen)}"
                        alt="Servicio de estética: ${escapeHtml(servicio.nombre)}"
                        loading="lazy"
                    >

                    <div class="catalog-card-body">

                        <span class="catalog-card-category">
                            ${categorias[servicio.categoria]}
                        </span>

                        <h2>${escapeHtml(servicio.nombre)}</h2>

                        <p class="catalog-card-desc">
                            ${escapeHtml(servicio.descripcion)}
                        </p>

                        <div class="catalog-card-meta">
                            <span>
                                <svg
                                    width="14"
                                    height="14"
                                    viewBox="0 0 24 24"
                                    fill="none"
                                    stroke="currentColor"
                                    stroke-width="1.7"
                                    aria-hidden="true"
                                >
                                    <circle cx="12" cy="12" r="9"/>
                                    <path d="M12 7v5l3 2"/>
                                </svg>

                                ${servicio.duracion} min
                            </span>

                            <strong>
                                ${colones(servicio.precio)}
                            </strong>
                        </div>

                        <a
                            class="catalog-card-cta"
                            href="/reservar/?servicio=${servicio.id}"
                        >
                            Ver y reservar
                        </a>

                    </div>
                </article>
            `).join("");
        } else {
            grid.innerHTML = `
                <p class="catalog-empty">
                    No encontramos servicios con esos filtros.
                    Probá otra búsqueda o limpiá los filtros.
                </p>
            `;
        }

        /* BOTONES DE PAGINACIÓN */

        pagination.replaceChildren();

        if (totalPaginas > 1) {
            function addButton(label, page, disabled, actual) {
                const button = document.createElement("button");

                button.type = "button";
                button.textContent = label;
                button.disabled = disabled;

                if (actual) {
                    button.setAttribute(
                        "aria-current",
                        "page"
                    );
                }

                button.setAttribute(
                    "aria-label",
                    label === "‹"
                        ? "Página anterior"
                        : label === "›"
                            ? "Página siguiente"
                            : "Página " + label
                );

                button.addEventListener("click", () => {
                    pagina = page;

                    render();

                    document.querySelector(
                        ".catalog-results"
                    )?.scrollIntoView({
                        behavior: "smooth",
                        block: "start"
                    });
                });

                pagination.append(button);
            }

            addButton(
                "‹",
                pagina - 1,
                pagina === 1,
                false
            );

            for (let i = 1; i <= totalPaginas; i++) {
                addButton(
                    String(i),
                    i,
                    false,
                    pagina === i
                );
            }

            addButton(
                "›",
                pagina + 1,
                pagina === totalPaginas,
                false
            );
        }
    }

    /* ==========================================
       EVENTOS DE FILTROS
       ========================================== */

    boxes.forEach((box) => {
        box.addEventListener("change", () => {
            pagina = 1;
            render();
        });
    });

    [search, sort, priceMin, priceMax].forEach((input) => {
        input.addEventListener("input", () => {
            pagina = 1;
            render();
        });
    });

    /* ==========================================
       LIMPIAR FILTROS
       ========================================== */

    document.getElementById("catalog-reset").addEventListener(
        "click",
        () => {
            boxes.forEach((box) => {
                box.checked = false;
            });

            search.value = "";
            priceMin.value = 0;
            priceMax.value = 90000;
            sort.value = "popular";

            pagina = 1;
            render();
        }
    );

    /* ==========================================
       CATEGORÍAS MÓVILES
       ========================================== */

    mobileCategories.forEach((button) => {
        button.addEventListener("click", () => {
            const target = boxes.find(
                (box) =>
                    box.name === "categoria" &&
                    box.value === button.dataset.mobileCategory
            );

            if (!target) return;

            const wasChecked = target.checked;

            boxes
                .filter((box) => box.name === "categoria")
                .forEach((box) => {
                    box.checked = false;
                });

            target.checked = !wasChecked;

            pagina = 1;
            render();
        });
    });

    /* ==========================================
       PANEL DE FILTROS EN MÓVIL
       ========================================== */

    const filterToggle = document.getElementById(
        "catalog-open-filters"
    );

    function toggleFilters(open) {
        panel.classList.toggle("is-open", open);

        if (filterToggle) {
            filterToggle.setAttribute(
                "aria-expanded",
                String(open)
            );
        }
    }

    if (filterToggle) {
        filterToggle.addEventListener("click", () => {
            toggleFilters(
                !panel.classList.contains("is-open")
            );
        });
    }

    const filterClose = document.getElementById(
        "catalog-close-filters"
    );

    if (filterClose) {
        filterClose.addEventListener("click", () => {
            toggleFilters(false);
        });
    }

    /* ==========================================
       BÚSQUEDA RECIBIDA DESDE INICIO
       ========================================== */

    const parametros = new URLSearchParams(
        window.location.search
    );

    const busquedaInicial = (
        parametros.get("q") || ""
    ).trim();

    const categoriaInicial =
        parametros.get("categoria");

    if (busquedaInicial) {
        search.value = busquedaInicial;
    }

    if (
        busquedaInicial ||
        (
            categoriaInicial &&
            categorias[categoriaInicial]
        )
    ) {
        /* Eliminar filtros que puedan ocultar
           los resultados de la búsqueda. */

        boxes
            .filter((box) =>
                box.name === "categoria" ||
                box.name === "duracion"
            )
            .forEach((box) => {
                box.checked = false;
            });

        /* Aplicar categoría recibida desde Inicio. */

        if (
            categoriaInicial &&
            categorias[categoriaInicial]
        ) {
            const categoriaBox = boxes.find(
                (box) =>
                    box.name === "categoria" &&
                    box.value === categoriaInicial
            );

            if (categoriaBox) {
                categoriaBox.checked = true;
            }
        }

        /* Mostrar todo el rango de precios. */

        priceMin.value = priceMin.min || "0";
        priceMax.value = priceMax.max || "90000";

        pagina = 1;
    }

    /* ==========================================
       INICIALIZACIÓN
       ========================================== */

    cargarServicios().then(render);
});
