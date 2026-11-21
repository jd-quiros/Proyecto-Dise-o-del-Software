document.addEventListener("DOMContentLoaded", () => {
    const tabs = document.querySelectorAll(".appointments-tab");
    const panels = document.querySelectorAll(".appointments-panel");

    function activarTab(tabSeleccionada) {
        const targetId = tabSeleccionada.dataset.target;

        tabs.forEach((tab) => {
            const activa = tab === tabSeleccionada;
            tab.classList.toggle("is-active", activa);
            tab.setAttribute("aria-selected", String(activa));
        });

        panels.forEach((panel) => {
            const activo = panel.id === targetId;
            panel.classList.toggle("is-active", activo);
            panel.hidden = !activo;
        });
    }

    tabs.forEach((tab) => {
        tab.addEventListener("click", () => activarTab(tab));
    });

    document.querySelectorAll(".appointment-action--outline").forEach((button) => {
        button.addEventListener("click", () => {
            alert("Próximamente podrás reprogramar esta cita desde el sistema.");
        });
    });

    document.querySelectorAll(".appointment-action--text").forEach((button) => {
        button.addEventListener("click", () => {
            alert("Próximamente podrás cancelar esta cita desde el sistema.");
        });
    });
});