
/* ==========================================
   SILKROAD ESTÉTICA - SKELETON LOADER

   Estados visuales de carga.
   Sin demoras artificiales.

   Uso para futuras consultas al backend:

   SilkRoadSkeleton.show(elemento, 6);
   SilkRoadSkeleton.hide(elemento);
   ========================================== */

(() => {
    "use strict";

    /* ==========================================
       ESTADO DE LOS SKELETONS
       ========================================== */

    const states = new WeakMap();

    function elementOf(target) {
        return typeof target === "string"
            ? document.querySelector(target)
            : target;
    }

    /* ==========================================
       MOSTRAR SKELETON
       ========================================== */

    function show(target, count = 3, type = "card") {
        const element = elementOf(target);

        if (!element || states.has(element)) {
            return;
        }

        const overlay = document.createElement("div");

        overlay.className = "sr-skeleton-overlay";
        overlay.setAttribute("aria-hidden", "true");

        const total = Math.max(
            1,
            Math.min(Number(count) || 3, 12)
        );

        for (let i = 0; i < total; i++) {
            const item = document.createElement("div");

            item.className = "sr-skeleton-item";

            if (type === "card") {
                const media = document.createElement("div");

                media.className = "sr-skeleton-media";

                item.append(media);
            }

            for (let j = 0; j < 3; j++) {
                const line = document.createElement("span");

                line.className =
                    "sr-skeleton-bar" +
                    (j === 2 ? " is-short" : "");

                item.append(line);
            }

            overlay.append(item);
        }

        element.classList.add(
            "sr-skeleton-region",
            "sr-loading"
        );

        element.setAttribute("aria-busy", "true");

        element.append(overlay);

        states.set(element, overlay);
    }

    /* ==========================================
       OCULTAR SKELETON
       ========================================== */

    function hide(target) {
        const element = elementOf(target);

        if (!element) {
            return;
        }

        const overlay = states.get(element);

        if (overlay) {
            overlay.remove();
        }

        states.delete(element);

        element.classList.remove("sr-loading");
        element.removeAttribute("aria-busy");
    }

    /* ==========================================
       API GLOBAL

       Disponible para servicios, tienda,
       reservas y panel de cuenta.
       ========================================== */

    window.SilkRoadSkeleton = Object.freeze({
        show,
        hide
    });

    /* ==========================================
       SKELETON AUTOMÁTICO DE IMÁGENES
       ========================================== */

    const tracked = new WeakSet();

    function watchImage(img) {
        if (
            tracked.has(img) ||
            img.closest(".sr-skeleton-overlay") ||
            img.dataset.noSkeleton === "true"
        ) {
            return;
        }

        tracked.add(img);

        // Si la imagen ya terminó de cargar,
        // no es necesario mostrar el skeleton.
        if (img.complete) {
            return;
        }

        const parent = img.parentElement;

        if (!parent) {
            return;
        }

        parent.classList.add("sr-skeleton-image");
        img.classList.add("sr-image-loading");

        function finish() {
            parent.classList.remove("sr-skeleton-image");
            img.classList.remove("sr-image-loading");
        }

        // Ocultar cuando la imagen cargue.
        img.addEventListener("load", finish, {
            once: true
        });

        // Evitar que el skeleton quede permanente
        // cuando una imagen no esté disponible.
        img.addEventListener("error", finish, {
            once: true
        });

        if (img.complete) {
            finish();
        }
    }

    /* ==========================================
       DETECTAR IMÁGENES
       ========================================== */

    function scan(root) {
        if (
            root.nodeType !== 1 &&
            root.nodeType !== 9
        ) {
            return;
        }

        if (root.matches?.("img")) {
            watchImage(root);
        }

        root.querySelectorAll?.("img").forEach(
            watchImage
        );
    }

    /* ==========================================
       INICIALIZACIÓN
       ========================================== */

    function boot() {
        scan(document);

        // Detectar imágenes agregadas dinámicamente,
        // por ejemplo, al buscar, filtrar o paginar
        // los servicios y productos.
        const observer = new MutationObserver(
            (changes) => {
                for (const change of changes) {
                    for (const node of change.addedNodes) {
                        scan(node);
                    }
                }
            }
        );

        observer.observe(document.body, {
            childList: true,
            subtree: true
        });
    }

    if (document.readyState === "loading") {
        document.addEventListener(
            "DOMContentLoaded",
            boot,
            { once: true }
        );
    } else {
        boot();
    }
})();
