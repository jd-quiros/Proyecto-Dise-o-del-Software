/* SILKROAD · Carrito, checkout y pago simulado conectados a la API.

   1. El carrito del visitante vive en localStorage (Modelo de datos 4.1).
      Se valida contra el servidor con POST /carrito/validar (precios y stock vigentes).
   2. Al pagar, se pasa al carrito persistente del cliente (POST /carrito/items),
      se elige la dirección (GET/POST /direcciones) y se crea el pedido con
      POST /checkout y una clave de idempotencia (RF-14, ADR-003).
   3. El pago usa la pasarela simulada: POST /pasarela-simulada/pagos/{id}.
      La pasarela notifica al backend por webhook firmado y el pedido pasa a "pagado". */

document.addEventListener("DOMContentLoaded", function () {
    "use strict";

    const api = window.SilkRoadAPI;
    const $ = function (id) { return document.getElementById(id); };
    const cartKey = "silkroad-cart";
    const attemptKey = "silkroad-checkout-key";

    let validated = null;   // última respuesta de /carrito/validar
    let currentPayment = null;

    /* ===== Carrito local ===== */

    function readCart() {
        try {
            const data = JSON.parse(localStorage.getItem(cartKey) || "{}");
            if (data && typeof data === "object" && !Array.isArray(data)) {
                return data;
            }
        } catch (error) {
            return {};
        }
        return {};
    }

    function writeCart(cart) {
        localStorage.setItem(cartKey, JSON.stringify(cart));
        let count = 0;
        for (const id in cart) {
            count = count + Number(cart[id]);
        }
        document.querySelectorAll(".cart-count").forEach(function (el) {
            el.textContent = String(count);
        });
    }

    function cartItems() {
        const cart = readCart();
        const items = [];
        for (const id in cart) {
            const quantity = Number(cart[id]);
            if (quantity > 0) {
                items.push({ producto_id: Number(id), cantidad: quantity });
            }
        }
        return items;
    }

    function setMessage(id, text, isError) {
        const el = $(id);
        el.textContent = text || "";
        el.classList.toggle("is-error", !!isError);
    }

    /* ===== Paso 1: mostrar y validar ===== */

    async function render() {
        const items = cartItems();
        writeCart(readCart());
        const container = $("cart-items");

        if (items.length === 0) {
            container.innerHTML = '<p class="cart-empty">Tu carrito está vacío. ' +
                '<a href="/tienda/">Ir a la tienda</a></p>';
            $("cart-subtotal").textContent = api.colones(0);
            $("cart-checkout-button").disabled = true;
            validated = null;
            return;
        }

        const result = await api.solicitar("POST", "/carrito/validar", { items: items });
        if (!result.ok) {
            container.innerHTML = '<p class="cart-empty">' +
                api.mensajeError(result, "No se pudo validar el carrito.") + "</p>";
            return;
        }
        validated = result.datos;

        const products = await api.solicitar("GET", "/productos?page_size=100");
        const images = {};
        if (products.ok) {
            for (const p of products.datos.resultados) {
                images[p.id] = p.imagen;
            }
        }

        container.replaceChildren();
        let allValid = true;
        for (const item of validated.items) {
            if (!item.valido) {
                allValid = false;
            }
            const row = document.createElement("article");
            row.className = "cart-item" + (item.valido ? "" : " is-invalid");
            const note = item.valido
                ? api.colones(item.precio) + " c/u · " + item.disponible + " disponibles"
                : "Sin existencias suficientes (" + item.disponible + " disponibles)";
            row.innerHTML =
                '<img alt="" src="' + (images[item.producto_id] || "") + '">' +
                "<div><strong></strong><small></small><br>" +
                '<button type="button" class="cart-remove">Quitar</button></div>' +
                '<div><div class="cart-qty"><button type="button" aria-label="Menos">−</button>' +
                "<span></span>" +
                '<button type="button" aria-label="Más">+</button></div>' +
                "<strong></strong></div>";
            row.querySelector("div strong").textContent = item.nombre;
            row.querySelector("div small").textContent = note;
            row.querySelector(".cart-qty span").textContent = String(item.cantidad);
            row.querySelectorAll("div > strong")[1].textContent = api.colones(item.subtotal);

            const buttons = row.querySelectorAll(".cart-qty button");
            buttons[0].addEventListener("click", function () { change(item.producto_id, -1); });
            buttons[1].addEventListener("click", function () { change(item.producto_id, 1); });
            row.querySelector(".cart-remove").addEventListener("click", function () {
                change(item.producto_id, -item.cantidad);
            });
            container.append(row);
        }

        $("cart-subtotal").textContent = api.colones(validated.total);
        $("cart-checkout-button").disabled = !allValid;
        setMessage("cart-message", allValid ? "" : "Ajustá las cantidades marcadas para continuar.", !allValid);
    }

    function change(productId, delta) {
        const cart = readCart();
        const next = Number(cart[productId] || 0) + delta;
        if (next <= 0) {
            delete cart[productId];
        } else {
            cart[productId] = next;
        }
        writeCart(cart);
        render();
    }

    /* ===== Direcciones ===== */

    async function loadAddresses(selectedId) {
        const result = await api.solicitar("GET", "/direcciones");
        const select = $("cart-address");
        select.replaceChildren();
        if (!result.ok) {
            return;
        }
        for (const d of result.datos) {
            const option = document.createElement("option");
            option.value = String(d.id);
            option.textContent = d.detalle + ", " + d.distrito + ", " + d.canton + ", " + d.provincia;
            if ((selectedId && d.id === selectedId) || (!selectedId && d.predeterminada)) {
                option.selected = true;
            }
            select.append(option);
        }
        if (result.datos.length === 0) {
            $("cart-address-form").hidden = false;
        }
    }

    $("cart-new-address-toggle").addEventListener("click", function () {
        $("cart-address-form").hidden = !$("cart-address-form").hidden;
    });

    $("cart-address-form").addEventListener("submit", async function (event) {
        event.preventDefault();
        const form = event.target;
        const body = {
            provincia: form.elements.provincia.value.trim(),
            canton: form.elements.canton.value.trim(),
            distrito: form.elements.distrito.value.trim(),
            detalle: form.elements.detalle.value.trim(),
            telefono: form.elements.telefono.value.replace(/\D/g, ""),
            predeterminada: true
        };
        const result = await api.solicitar("POST", "/direcciones", body);
        if (!result.ok) {
            setMessage("cart-message", api.mensajeError(result, "Revisá los datos de la dirección."), true);
            return;
        }
        form.reset();
        form.hidden = true;
        setMessage("cart-message", "Dirección guardada.", false);
        loadAddresses(result.datos.id);
    });

    /* ===== Paso 2: checkout ===== */

    function newKey() {
        if (window.crypto && window.crypto.randomUUID) {
            return window.crypto.randomUUID();
        }
        return String(Date.now()) + "-" + String(Math.random()).slice(2);
    }

    // Copia el carrito local al carrito persistente del cliente.
    async function syncServerCart() {
        const current = await api.solicitar("GET", "/carrito");
        if (current.ok) {
            for (const item of current.datos.items) {
                await api.solicitar("DELETE", "/carrito/items/" + item.producto_id);
            }
        }
        for (const item of cartItems()) {
            const r = await api.solicitar("POST", "/carrito/items", item);
            if (!r.ok) {
                return r;
            }
        }
        return { ok: true };
    }

    $("cart-checkout-button").addEventListener("click", async function () {
        if (!api.haySesion()) {
            api.pedirSesion();
            return;
        }
        const button = $("cart-checkout-button");
        if ($("cart-delivery").hidden) {
            $("cart-delivery").hidden = false;
            button.textContent = "Confirmar pedido";
            await loadAddresses(null);
            return;
        }

        const addressId = Number($("cart-address").value);
        if (!addressId) {
            setMessage("cart-message", "Agregá una dirección para continuar.", true);
            return;
        }

        button.disabled = true;
        setMessage("cart-message", "Creando el pedido…", false);

        const synced = await syncServerCart();
        if (!synced.ok) {
            button.disabled = false;
            setMessage("cart-message", api.mensajeError(synced, "No se pudo preparar el carrito."), true);
            return;
        }

        // La misma clave se reutiliza si el usuario reintenta: el backend no duplica el pedido.
        let key = sessionStorage.getItem(attemptKey);
        if (!key) {
            key = newKey();
            sessionStorage.setItem(attemptKey, key);
        }

        const result = await api.solicitar("POST", "/checkout", {
            direccion_id: addressId,
            metodo_entrega: $("cart-delivery-method").value,
            metodo_pago: "tarjeta"
        }, { encabezados: { "Idempotency-Key": key } });

        button.disabled = false;
        if (!result.ok) {
            setMessage("cart-message", api.mensajeError(result, "No se pudo crear el pedido."), true);
            if (result.estado === 409) {
                sessionStorage.removeItem(attemptKey);
                render();
            }
            return;
        }

        const pedido = result.datos.pedido;
        currentPayment = result.datos.pago;
        $("pay-order").textContent = "#" + pedido.id;
        $("pay-shipping").textContent = api.colones(pedido.envio);
        $("pay-total").textContent = api.colones(pedido.total);
        if (currentPayment.expira_en) {
            $("pay-expires").textContent = "Las unidades quedan apartadas hasta las " +
                api.hora(currentPayment.expira_en) + " (15 minutos).";
        }
        $("cart-checkout").hidden = true;
        $("cart-payment").hidden = false;
        $("cart-title").textContent = "Pago";
    });

    /* ===== Paso 3: pago simulado ===== */

    async function waitForPayment(paymentId) {
        for (let attempt = 0; attempt < 10; attempt++) {
            const r = await api.solicitar("GET", "/pagos/" + paymentId);
            if (r.ok && r.datos.estado !== "pendiente") {
                return r.datos;
            }
            await new Promise(function (resolve) { setTimeout(resolve, 700); });
        }
        return { estado: "pendiente" };
    }

    $("pay-form").addEventListener("submit", async function (event) {
        event.preventDefault();
        if (!currentPayment) return;
        const button = $("pay-button");
        button.disabled = true;
        setMessage("pay-message", "Procesando el pago…", false);

        const card = $("pay-card").value.replace(/\D/g, "");
        const sent = await api.solicitar("POST", "/pasarela-simulada/pagos/" + currentPayment.id, { tarjeta: card });
        if (!sent.ok) {
            button.disabled = false;
            setMessage("pay-message", api.mensajeError(sent, "La pasarela rechazó la solicitud."), true);
            return;
        }

        const payment = await waitForPayment(currentPayment.id);
        sessionStorage.removeItem(attemptKey);
        $("cart-payment").hidden = true;
        $("cart-result").hidden = false;

        if (payment.estado === "aprobado") {
            writeCart({});
            render();
            $("result-icon").textContent = "✓";
            $("result-title").textContent = "¡Pago aprobado!";
            $("result-text").textContent = "Tu pedido #" + payment.pedido_id +
                " quedó pagado. El inventario se actualizó y podés seguirlo en Mis pedidos.";
            $("cart-title").textContent = "Pedido confirmado";
        } else if (payment.estado === "rechazado") {
            $("result-icon").textContent = "✕";
            $("result-title").textContent = "Pago rechazado";
            $("result-text").textContent = "La tarjeta fue rechazada. El pedido se canceló y las unidades " +
                "apartadas volvieron al inventario. Tu carrito sigue guardado para intentarlo de nuevo.";
            $("cart-title").textContent = "Pago rechazado";
        } else {
            $("result-icon").textContent = "…";
            $("result-title").textContent = "Pago pendiente";
            $("result-text").textContent = "La pasarela todavía no confirma el pago. " +
                "Si no se confirma, las unidades apartadas se liberan solas al vencer la reserva.";
        }
    });

    /* ===== Inicio ===== */

    if (!api.haySesion()) {
        setMessage("cart-session-note", "Para pagar vas a tener que iniciar sesión.", false);
    }
    render();
});
