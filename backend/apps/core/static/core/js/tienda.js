
/* SILKROAD - TIENDA | Datos y carrito de demostración, sin backend */
(() => {
    'use strict';
    const images = {
        serum: 'https://images.unsplash.com/photo-1608248543803-ba4f8c70ae0b?auto=format&fit=crop&w=1000&q=85',
        shampoo: 'https://images.unsplash.com/photo-1608571423902-eed4a5ad8108?auto=format&fit=crop&w=1000&q=85',
        cream: 'https://images.unsplash.com/photo-1556229010-6c3f2c9ca5f8?auto=format&fit=crop&w=1000&q=85',
        oil: 'https://images.unsplash.com/photo-1601049541289-9b1b7bbbfe19?auto=format&fit=crop&w=1000&q=85'
    };

    const products = [
        { id:'serum', name:'Sérum hidratante 30 ml', detailName:'Sérum hidratante con ácido hialurónico', category:'facial', price:18500, stock:3, img:images.serum, description:'Hidrata en profundidad y deja la piel suave. Ideal después de una limpieza facial. Uso diario, mañana y noche. 30 ml.' },
        { id:'shampoo', name:'Shampoo reparador 300 ml', category:'cabello', price:12900, stock:12, img:images.shampoo, description:'Limpieza suave con ingredientes nutritivos para recuperar el brillo del cabello. 300 ml.' },
        { id:'crema', name:'Crema nutritiva de noche', category:'facial', price:21000, stock:8, img:images.cream, description:'Tratamiento nocturno que ayuda a mantener la piel nutrida y con sensación de suavidad.' },
        { id:'aceite-argan', name:'Aceite capilar de argán', category:'cabello', price:15500, stock:0, img:images.oil, description:'Aceite para aportar brillo y suavidad al cabello.' },
        { id:'manteca', name:'Manteca corporal de karité', category:'corporal', price:14000, stock:7, img:images.cream, description:'Cuidado corporal enriquecido para una piel suave.' },
        { id:'tonico', name:'Tónico de rosas 120 ml', category:'facial', price:9800, stock:10, img:images.serum, description:'Tónico facial fresco y delicado para completar tu rutina.' },
        { id:'masaje', name:'Aceite de masaje relajante', category:'corporal', price:11500, stock:6, img:images.oil, description:'Aceite corporal para acompañar momentos de relajación.' },
        { id:'acondicionador', name:'Acondicionador nutritivo', category:'cabello', price:12900, stock:10, img:images.shampoo, description:'Cuidado capilar para facilitar el desenredado y la suavidad.' }
    ];

    const categories = {
        facial: 'Cuidado facial',
        cabello: 'Cabello',
        corporal: 'Corporal',
        maquillaje: 'Maquillaje'
    };

    const money = amount =>
        '₡' + amount.toLocaleString('es-CR').replace(/\./g, ' ');

    const normalize = value =>
        String(value)
            .toLocaleLowerCase('es')
            .normalize('NFD')
            .replace(/[\u0300-\u036f]/g, '');

    const escapeHtml = text =>
        String(text).replace(/[&<>"']/g, char => ({
            '&': '&amp;',
            '<': '&lt;',
            '>': '&gt;',
            '"': '&quot;',
            "'": '&#39;'
        }[char]));

    const productUrl = product =>
        '/tienda/producto/?id=' + encodeURIComponent(product.id);

    /* ==========================================
       CARRITO DE DEMOSTRACIÓN
       ========================================== */

    const cartKey = 'silkroad-demo-cart';

    function readCart() {
        try {
            const data = JSON.parse(localStorage.getItem(cartKey) || '{}');

            return data &&
                typeof data === 'object' &&
                !Array.isArray(data)
                ? data
                : {};
        } catch {
            return {};
        }
    }

    function countCart(cart) {
        return Object.values(cart).reduce(
            (sum, n) =>
                sum + (
                    Number.isFinite(+n)
                        ? Math.max(0, +n)
                        : 0
                ),
            0
        );
    }

    function syncCart() {
        const count = countCart(readCart());

        document.querySelectorAll('.cart-count').forEach(el => {
            el.textContent = String(count);
        });
    }

    function addToCart(id, qty = 1) {
        const product = products.find(item => item.id === id);

        if (!product || product.stock <= 0) {
            return;
        }

        const cart = readCart();

        const current = Math.min(
            product.stock,
            Math.max(0, Number(cart[id]) || 0)
        );

        const next = Math.min(product.stock, current + qty);

        cart[id] = next;

        localStorage.setItem(cartKey, JSON.stringify(cart));

        syncCart();

        const msg = document.getElementById('shop-cart-feedback') || document.getElementById('home-care-feedback');

        if (msg) {
            msg.textContent =
                next === current
                    ? `Ya alcanzaste el máximo disponible de ${product.name}.`
                    : `${product.name} agregado al carrito de demostración.`;
        }
    }

    /* ==========================================
       TARJETAS DE PRODUCTOS
       ========================================== */

    const bagSvg = `
        <svg
            width="14"
            height="14"
            viewBox="0 0 24 24"
            stroke="currentColor"
            stroke-width="1.7"
            fill="none"
            aria-hidden="true"
        >
            <path d="M5 9h14l1 12H4L5 9ZM9 9V6a3 3 0 0 1 6 0v3"/>
        </svg>
    `;

    function card(product) {
        const sold = product.stock === 0;

        return `
            <article class="shop-product">

                <a
                    class="shop-product-photo"
                    href="${productUrl(product)}"
                    aria-label="Ver ${escapeHtml(product.name)}"
                >
                    <img
                        src="${escapeHtml(product.img)}"
                        alt="${escapeHtml(product.name)}"
                        loading="lazy"
                    >

                    ${sold
                        ? '<span class="shop-sold-out">◉ Agotado</span>'
                        : ''
                    }
                </a>

                <p class="shop-product-category">
                    ${categories[product.category]}
                </p>

                <h2 class="shop-product-title">
                    <a href="${productUrl(product)}">
                        ${escapeHtml(product.name)}
                    </a>
                </h2>

                <p class="shop-product-price">
                    ${money(product.price)}
                </p>

                <button
                    type="button"
                    class="shop-add-button"
                    data-add-to-cart="${product.id}"
                    ${sold ? 'disabled' : ''}
                >
                    ${sold
                        ? 'Sin existencias'
                        : bagSvg + ' <span>Agregar al carrito</span>'
                    }
                </button>

            </article>
        `;
    }

    function setupCards(container) {
        container.addEventListener('click', event => {
            const button = event.target.closest('[data-add-to-cart]');

            if (button && !button.disabled) {
                addToCart(button.dataset.addToCart);
            }
        });
    }

    /* ==========================================
       CATÁLOGO DE TIENDA
       ========================================== */

    function setupCatalog() {
        const grid = document.getElementById('shop-grid');

        if (!grid) {
            return;
        }

        const search = document.getElementById('shop-search');
        const category = document.getElementById('shop-category');
        const sort = document.getElementById('shop-sort');

        const chips = [
            ...document.querySelectorAll('[data-shop-category]')
        ];

        document
            .getElementById('shop-filter-form')
            .addEventListener('submit', e => e.preventDefault());

        function render() {
            const chosen = category.value;
            const query = normalize(search.value.trim());

            const filtered = products.filter(product =>
                (chosen === 'todos' ||
                    product.category === chosen) &&

                normalize(
                    product.name + ' ' +
                    (product.detailName || '') + ' ' +
                    categories[product.category]
                ).includes(query)
            );

            /* ORDENAMIENTO */

            if (sort.value === 'precio-asc') {
                filtered.sort((a, b) => a.price - b.price);
            }

            if (sort.value === 'precio-desc') {
                filtered.sort((a, b) => b.price - a.price);
            }

            if (sort.value === 'nombre') {
                filtered.sort((a, b) =>
                    a.name.localeCompare(b.name, 'es')
                );
            }

            /* MOSTRAR PRODUCTOS */

            grid.innerHTML = filtered.length
                ? filtered.map(card).join('')
                : `
                    <p class="shop-empty">
                        No encontramos productos con esos filtros.
                    </p>
                `;

            document.getElementById('shop-result-count').textContent =
                `${filtered.length} ${
                    filtered.length === 1
                        ? 'producto'
                        : 'productos'
                }`;

            /* SINCRONIZAR CATEGORÍAS */

            chips.forEach(chip => {
                const selected =
                    chip.dataset.shopCategory === chosen;

                chip.classList.toggle('selected', selected);

                chip.setAttribute(
                    'aria-pressed',
                    String(selected)
                );

                chip.textContent =
                    (selected ? '✓ ' : '') +
                    (
                        chip.dataset.shopCategory === 'todos'
                            ? 'Todas'
                            : categories[chip.dataset.shopCategory]
                    );
            });
        }

        /* EVENTOS */

        chips.forEach(chip => {
            chip.addEventListener('click', () => {
                category.value = chip.dataset.shopCategory;
                render();
            });
        });

        [category, sort].forEach(el => {
            el.addEventListener('change', render);
        });

        search.addEventListener('input', render);

        setupCards(grid);

        render();
    }

    /* ==========================================
       DETALLE DE PRODUCTO
       ========================================== */

    function setupProduct() {
        const title = document.getElementById('detail-title');

        if (!title) {
            return;
        }

        const id =
            new URLSearchParams(location.search).get('id') || 'serum';

        const product = products.find(p => p.id === id);

        if (!product) {
            title.textContent = 'Producto no encontrado';

            document.getElementById('shop-detail-content').innerHTML = `
                <div class="shop-empty">
                    <h1>Producto no encontrado</h1>
                    <p>
                        <a href="/tienda/">
                            Volver a la tienda
                        </a>
                    </p>
                </div>
            `;

            return;
        }

        const name = product.detailName || product.name;

        document.title = name + ' | SilkRoad Estética';

        title.textContent = name;

        document.getElementById('detail-breadcrumb-category').textContent =
            categories[product.category];

        document.getElementById('detail-breadcrumb-name').textContent =
            product.name;

        document.getElementById('detail-category').textContent =
            categories[product.category].toLocaleUpperCase('es');

        document.getElementById('detail-image').src = product.img;

        document.getElementById('detail-image').alt = name;

        document.getElementById('detail-price').textContent =
            money(product.price);

        document.getElementById('detail-description').textContent =
            product.description;

        /* DISPONIBILIDAD */

        const stock = document.getElementById('detail-stock');

        stock.textContent = product.stock
            ? ` Quedan ${product.stock} unidades`
            : 'Agotado';

        stock.classList.toggle('is-out', !product.stock);

        /* SELECTOR DE CANTIDAD */

        const quantity = document.getElementById('detail-quantity');
        const minus = document.getElementById('detail-minus');
        const plus = document.getElementById('detail-plus');
        const add = document.getElementById('detail-add');

        let current = 1;

        function update() {
            quantity.textContent = String(current);

            minus.disabled = current <= 1 || !product.stock;

            plus.disabled =
                current >= Math.min(product.stock, 5) ||
                !product.stock;

            add.disabled = !product.stock;

            if (!product.stock) {
                add.querySelector('span').textContent = 'Agotado';
            }
        }

        minus.addEventListener('click', () => {
            current = Math.max(1, current - 1);
            update();
        });

        plus.addEventListener('click', () => {
            current = Math.min(
                5,
                product.stock,
                current + 1
            );

            update();
        });

        add.addEventListener('click', () => {
            addToCart(product.id, current);
        });

        /* PRODUCTOS RECOMENDADOS */

        const recs = products
            .filter(p => p.id !== product.id && p.stock > 0)
            .sort(
                (a, b) =>
                    (a.category === product.category ? 1 : 0) -
                    (b.category === product.category ? 1 : 0)
            )
            .slice(0, 4);

        const recommendations = document.getElementById(
            'shop-recommendations-grid'
        );

        recommendations.innerHTML = recs.map(card).join('');

        setupCards(recommendations);

        update();
    }

    function cartItems() {
        const cart = readCart();
        return products
            .map(product => ({
                ...product,
                quantity: Math.min(product.stock, Math.floor(Number(cart[product.id]) || 0))
            }))
            .filter(product => product.quantity > 0);
    }

    function cartTotal(items) {
        return items.reduce((total, item) => total + item.price * item.quantity, 0);
    }

    function setupCart() {
        const page = document.getElementById('purchase-cart');
        if (!page) return;

        const rows = document.getElementById('purchase-cart-items');
        const continueLink = document.getElementById('purchase-checkout-link');

        function render() {
            const items = cartItems();
            rows.innerHTML = items.map(item => `
                <article class="purchase-row">
                  <img src="${item.img}" alt="" width="64" height="64">
                  <div>
                    <a href="${productUrl(item)}">${escapeHtml(item.name)}</a>
                    <p class="purchase-note">${money(item.price)} por unidad</p>
                    <div class="purchase-controls">
                      <button type="button" data-product-id="${item.id}" data-action="decrease"
                        aria-label="Reducir cantidad de ${escapeHtml(item.name)}" ${item.quantity === 1 ? 'disabled' : ''}>−</button>
                      <span aria-label="Cantidad">${item.quantity}</span>
                      <button type="button" data-product-id="${item.id}" data-action="increase"
                        aria-label="Aumentar cantidad de ${escapeHtml(item.name)}" ${item.quantity === item.stock ? 'disabled' : ''}>+</button>
                      <button type="button" data-product-id="${item.id}" data-action="remove"
                        aria-label="Eliminar ${escapeHtml(item.name)}">Eliminar</button>
                    </div>
                  </div>
                  <strong>${money(item.price * item.quantity)}</strong>
                </article>`).join('');
            document.getElementById('purchase-cart-empty').hidden = items.length > 0;
            document.getElementById('purchase-cart-total').textContent = money(cartTotal(items));
            continueLink.hidden = items.length === 0;
            syncCart();
        }

        rows.addEventListener('click', event => {
            const button = event.target.closest('button[data-product-id]');
            if (!button) return;
            const { productId, action } = button.dataset;
            const item = cartItems().find(product => product.id === productId);
            if (!item) return;

            const cart = readCart();
            if (action === 'remove') {
                delete cart[productId];
            } else {
                const change = action === 'increase' ? 1 : -1;
                cart[productId] = Math.min(item.stock, Math.max(1, item.quantity + change));
            }
            localStorage.setItem(cartKey, JSON.stringify(cart));
            render();

            const controls = [...rows.querySelectorAll('button:not(:disabled)')];
            const next = controls.find(control => control.dataset.productId === productId &&
                control.dataset.action === action);
            (next || controls[0] || page.querySelector('.purchase-link')).focus();
        });
        render();
    }

    function setupCheckout() {
        const form = document.getElementById('purchase-checkout');
        if (!form) return;

        const empty = document.getElementById('purchase-checkout-empty');

        function render(items) {
            form.hidden = items.length === 0;
            empty.hidden = !form.hidden;
            document.getElementById('purchase-checkout-items').innerHTML = items.map(item => `
                <li><span>${item.quantity} × ${escapeHtml(item.name)}</span>
                <strong>${money(item.price * item.quantity)}</strong></li>`).join('');
            document.getElementById('purchase-checkout-total').textContent = money(cartTotal(items));
        }

        const items = cartItems();
        render(items);
        window.addEventListener('pageshow', () => render(cartItems()));
        form.addEventListener('submit', event => {
            event.preventDefault();
            const currentItems = cartItems();
            if (!currentItems.length) {
                render(currentItems);
                return;
            }

            const order = {
                id: `SR-${Date.now()}`,
                date: new Intl.DateTimeFormat('es-CR', { dateStyle: 'medium' }).format(new Date()),
                items: currentItems.map(item => `${item.quantity} × ${item.name}`).join(' · '),
                products: currentItems.map(({ name, quantity }) => ({ name, quantity })),
                total: cartTotal(currentItems),
                status: 'En preparación',
                type: 'current'
            };

            try {
                const key = 'silkroad-demo-orders';
                const saved = JSON.parse(localStorage.getItem(key) || '[]');
                const orders = Array.isArray(saved) ? saved : [];
                localStorage.setItem(key, JSON.stringify([order, ...orders]));
                localStorage.removeItem(cartKey);
            } catch {
                const error = document.getElementById('purchase-checkout-error');
                error.textContent = 'No pudimos guardar el pedido en este navegador.';
                error.hidden = false;
                return;
            }
            location.assign(`${form.dataset.confirmUrl}?id=${encodeURIComponent(order.id)}`);
        });
    }

    /* ==========================================
       INICIALIZACIÓN
       ========================================== */

    document.addEventListener('DOMContentLoaded', () => {
        syncCart();
        setupCatalog();
        setupProduct();
        setupCart();
        setupCheckout();
        document.querySelectorAll('.home-care-add-button:not(:disabled)').forEach(button => {
            button.addEventListener('click', () => {
                const product = products.find(item => item.name === button.dataset.product);
                if (product) addToCart(product.id);
            });
        });
    });

})();
