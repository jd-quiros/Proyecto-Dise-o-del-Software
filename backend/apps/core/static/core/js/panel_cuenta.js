
/* SILKROAD · Panel de cuenta.
   Interacciones y datos exclusivamente demostrativos. */

(() => {
  'use strict';

  const detail = document.getElementById('purchase-order');
  const page = detail ? 'pedido' : document.body.dataset.portalPage;
  if (!page) return;

  const $ = (id) => document.getElementById(id);

  const escapeHTML = (value) =>
    String(value).replace(/[&<>"']/g, (c) => ({
      '&': '&amp;',
      '<': '&lt;',
      '>': '&gt;',
      '"': '&quot;',
      "'": '&#39;'
    }[c]));

  const money = (n) =>
    '₡' + Number(n).toLocaleString('es-CR');

  const storage = {
    get(key, fallback) {
      try {
        const x = localStorage.getItem(key);
        return x ? JSON.parse(x) : fallback;
      } catch {
        return fallback;
      }
    },
    set(key, value) {
      try {
        localStorage.setItem(key, JSON.stringify(value));
        return true;
      } catch {
        return false;
      }
    }
  };

  function initTabs() {
    const tabs = [...document.querySelectorAll('.portal-tab')];
    if (!tabs.length) return;

    function activate(tab) {
      tabs.forEach((t) => {
        const active = t === tab;
        t.classList.toggle('is-active', active);
        t.setAttribute('aria-selected', String(active));
        t.tabIndex = active ? 0 : -1;

        const panel = $(t.getAttribute('aria-controls'));
        if (panel) panel.hidden = !active;
      });
    }

    tabs.forEach((tab, index) => {
      tab.addEventListener('click', () => activate(tab));

      tab.addEventListener('keydown', (e) => {
        if (!['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(e.key)) {
          return;
        }

        e.preventDefault();

        const next = e.key === 'Home'
          ? 0
          : e.key === 'End'
            ? tabs.length - 1
            : (index + (e.key === 'ArrowRight' ? 1 : -1)
              + tabs.length) % tabs.length;

        activate(tabs[next]);
        tabs[next].focus();
      });
    });
  }

  initTabs();

  // ===============================
  // MIS CITAS
  // ===============================

  if (page === 'mis-citas') {
    const upcoming = [
      {
        date: '2026-12-19',
        time: '9:00 a. m.',
        name: 'Limpieza facial profunda',
        duration: 75,
        person: 'Andrea M.',
        status: 'Confirmada',
        id: 18
      },
      {
        date: '2026-12-22',
        time: '1:00 p. m.',
        name: 'Microblading',
        duration: 120,
        person: 'Valeria R.',
        status: 'Confirmada',
        id: 0
      },
      {
        date: '2027-01-05',
        time: '3:00 p. m.',
        name: 'Corte y peinado',
        duration: 60,
        person: 'Sofía C.',
        status: 'Pendiente',
        id: 6
      }
    ];

    const history = [
      {
        date: '2026-09-10',
        time: '10:00 a. m.',
        name: 'Masaje relajante',
        duration: 60,
        person: 'Andrea M.',
        status: 'Completada',
        id: 14
      },
      {
        date: '2026-08-18',
        time: '4:00 p. m.',
        name: 'Laminado de cejas',
        duration: 60,
        person: 'Valeria R.',
        status: 'Completada',
        id: 2
      }
    ];

    function card(x, isHistory) {
      const d = new Date(x.date + 'T12:00:00');

      const month = new Intl.DateTimeFormat('es-CR', {
        month: 'short'
      }).format(d).replace('.', '').toUpperCase();

      const when = new Intl.DateTimeFormat('es-CR', {
        weekday: 'short',
        day: 'numeric',
        month: 'short',
        year: 'numeric'
      }).format(d);

      const less24 = !isHistory &&
        d.getTime() - Date.now() < 24 * 3600000;

      const cls = x.status === 'Pendiente'
        ? 'warn'
        : x.status === 'Completada'
          ? 'neutral'
          : 'ok';

      const actions = isHistory
        ? `<a class="portal-outline"
             href="/reservar/?servicio=${x.id}">
             Reservar de nuevo
           </a>`
        : `
          <button type="button"
            class="portal-outline"
            data-demo-action="reprogramar"
            data-id="${x.id}"
            ${less24 ? 'disabled' : ''}>
            Reprogramar
          </button>

          <button type="button"
            class="portal-quiet"
            data-demo-action="cancelar"
            ${less24 ? 'disabled' : ''}>
            Cancelar
          </button>

          ${less24
            ? `<small class="portal-disabled-note">
                 Faltan menos de 24 h.
                 Escribinos para cambiarla.
               </small>`
            : ''}
        `;

      return `
        <article class="portal-card">
          <div class="portal-card-main">
            <div class="portal-date">
              <small>${month}</small>
              <strong>
                ${String(d.getDate()).padStart(2, '0')}
              </strong>
            </div>

            <div class="portal-card-info">
              <div class="portal-card-title">
                <h2>${escapeHTML(x.name)}</h2>
                <span class="portal-status ${cls}">
                  ${escapeHTML(x.status)}
                </span>
              </div>

              <div class="portal-card-meta">
                <span>
                  ◷ ${escapeHTML(when)} ·
                  ${escapeHTML(x.time)}
                  (${x.duration} min)
                </span>
                <span>♙ ${escapeHTML(x.person)}</span>
              </div>
            </div>
          </div>

          <div class="portal-card-actions">
            ${actions}
          </div>
        </article>
      `;
    }

    $('appointment-upcoming').innerHTML =
      upcoming.map((x) => card(x, false)).join('');

    $('appointment-history').innerHTML =
      history.map((x) => card(x, true)).join('');

    document.querySelectorAll('[data-demo-action]')
      .forEach((btn) => {
        btn.addEventListener('click', () => {
          if (btn.dataset.demoAction === 'reprogramar') {
            const confirmed = window.confirm(
              'Esta es una demostración: abrir Reservas ' +
              'permitirá elegir otra fecha, pero NO modificará ' +
              'la cita actual. ¿Continuar?'
            );

            if (confirmed) {
              location.href =
                '/reservar/?servicio=' +
                encodeURIComponent(btn.dataset.id);
            }
          } else {
            alert(
              'La cancelación real estará disponible al ' +
              'conectar el módulo con Django. ' +
              'No se modificó ninguna cita.'
            );
          }
        });
      });
  }

  // ===============================
  // MIS PEDIDOS
  // ===============================

  if (page === 'mis-pedidos' || detail) {
    const savedOrders = storage.get('silkroad-demo-orders', []);
    const orders = [
      ...(Array.isArray(savedOrders) ? savedOrders : []),
      {
        id: 'SR-2026-0142',
        date: '18 nov 2026',
        items: 'Sérum hidratante 30 ml · Shampoo reparador 300 ml',
        total: 31400,
        status: 'En preparación',
        type: 'current'
      },
      {
        id: 'SR-2026-0136',
        date: '10 nov 2026',
        items: 'Crema nutritiva de noche',
        total: 21000,
        status: 'En camino',
        type: 'current'
      },
      {
        id: 'SR-2026-0098',
        date: '22 set 2026',
        items: 'Sérum hidratante 30 ml',
        total: 18500,
        status: 'Entregado',
        type: 'history'
      }
    ];

    if (detail) {
      const id = new URLSearchParams(location.search).get('id');
      const order = orders.find((item) => item.id === id);
      if (!order) {
        $('purchase-order-missing').hidden = false;
        return;
      }

      $('purchase-order-id').textContent = `Pedido ${order.id}`;
      $('purchase-order-status').textContent = order.status;
      $('purchase-order-date').textContent = order.date;
      $('purchase-order-total').textContent = money(order.total);
      const items = Array.isArray(order.products)
        ? order.products.map((product) => `${product.quantity} × ${product.name}`)
        : order.items.split(' · ');
      for (const name of items) {
        const item = document.createElement('li');
        item.textContent = name;
        $('purchase-order-items').append(item);
      }
      detail.hidden = false;
      return;
    }

    function card(x) {
      return `
        <article class="portal-card">
          <div class="portal-card-info">
            <div class="portal-card-title">
              <h2>Pedido ${escapeHTML(x.id)}</h2>
              <span class="portal-status ${
                x.type === 'history' ? 'ok' : 'warn'
              }">
                ${escapeHTML(x.status)}
              </span>
            </div>

            <div class="portal-order-meta">
              Realizado el ${escapeHTML(x.date)} ·
              Total: <strong>${money(x.total)}</strong>
            </div>

            <p class="portal-order-products">
              ${escapeHTML(x.items)}
            </p>
          </div>

          <div class="portal-card-actions">
            <a class="portal-outline"
              href="${$('orders-current').dataset.detailUrl}?id=${encodeURIComponent(x.id)}">
              Ver detalle
            </a>
          </div>
        </article>
      `;
    }

    $('orders-current').innerHTML =
      orders.filter((x) => x.type === 'current')
        .map(card).join('');

    $('orders-history').innerHTML =
      orders.filter((x) => x.type === 'history')
        .map(card).join('');


  }

  // ===============================
  // VALIDACIONES
  // ===============================

  function check(input, message) {
    input.setAttribute('aria-invalid', String(!!message));

    const msg = $(input.id + '-error');
    if (msg) msg.textContent = message;

    return !message;
  }

  function validEmail(s) {
    return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(s);
  }

  // ===============================
  // PERFIL
  // ===============================

  if (page === 'perfil') {
    const form = $('profile-form');
    const fields = ['first', 'last', 'email', 'phone'];

    const stored = storage.get('silkroad-demo-profile', null);

    if (stored) {
      fields.forEach((name) => {
        if (typeof stored[name] === 'string') {
          form.elements[name].value = stored[name];
        }
      });
    }

    function validate() {
      let ok = true;

      for (const name of fields) {
        const input = form.elements[name];
        const value = input.value.trim();
        let error = '';

        if (name === 'first' || name === 'last') {
          error = value.length < 2
            ? 'Ingresá al menos 2 caracteres.'
            : '';
        } else if (name === 'email') {
          error = validEmail(value)
            ? ''
            : 'Ingresá un correo válido.';
        } else {
          error = value.replace(/\D/g, '').length >= 8
            ? ''
            : 'Ingresá un teléfono válido de al menos 8 dígitos.';
        }

        if (!check(input, error)) ok = false;
      }

      return ok;
    }

    form.addEventListener('submit', (e) => {
      e.preventDefault();

      if (!validate()) {
        form.querySelector('[aria-invalid="true"]')?.focus();
        return;
      }

      const data = Object.fromEntries(
        fields.map((name) => [
          name,
          form.elements[name].value.trim()
        ])
      );

      const saved = storage.set(
        'silkroad-demo-profile',
        data
      );

      $('profile-feedback').textContent = saved
        ? 'Datos guardados en este navegador como ' +
          'DEMOSTRACIÓN. No se actualizaron en el servidor.'
        : 'No fue posible guardar los datos en este navegador.';
    });
  }

  // ===============================
  // DIRECCIONES
  // ===============================

  if (page === 'direcciones') {
    const key = 'silkroad-demo-addresses';
    const form = $('address-form');
    const list = $('address-list');

    let addresses = storage.get(key, [
      {
        id: 'demo-1',
        label: 'Casa',
        recipient: 'María Solano',
        province: 'Alajuela',
        canton: 'Alajuela',
        line: 'Alajuela centro, 200 m norte del parque',
        phone: '8882 3456',
        default: true
      }
    ]);

    if (!Array.isArray(addresses)) {
      addresses = [];
    }

    let editing = null;

    function persist() {
      if (!storage.set(key, addresses)) {
        $('address-feedback').textContent =
          'No se pudieron guardar los cambios localmente.';
      }
    }

    function render() {
      list.innerHTML = addresses.length
        ? addresses.map((x) => `
          <article class="portal-address-card">
            <div>
              ${x.default
                ? '<span class="portal-default">Principal</span>'
                : ''}

              <h2>${escapeHTML(x.label)}</h2>

              <p>${escapeHTML(x.recipient)}
${escapeHTML(x.line)}
${escapeHTML(x.canton)}, ${escapeHTML(x.province)}
Tel. ${escapeHTML(x.phone)}</p>
            </div>

            <div class="portal-address-actions">
              <button type="button"
                class="portal-outline"
                data-edit="${escapeHTML(x.id)}">
                Editar
              </button>

              <button type="button"
                class="portal-quiet"
                data-delete="${escapeHTML(x.id)}">
                Eliminar
              </button>

              ${!x.default
                ? `<button type="button"
                     class="portal-quiet"
                     data-default="${escapeHTML(x.id)}">
                     Hacer principal
                   </button>`
                : ''}
            </div>
          </article>
        `).join('')
        : `<div class="portal-empty">
             Todavía no tenés direcciones guardadas
             en esta demostración.
           </div>`;

      list.querySelectorAll('[data-edit]')
        .forEach((btn) => {
          btn.addEventListener('click', () => {
            openForm(btn.dataset.edit);
          });
        });

      list.querySelectorAll('[data-delete]')
        .forEach((btn) => {
          btn.addEventListener('click', () => {
            if (!confirm(
              '¿Eliminar esta dirección de demostración?'
            )) return;

            addresses = addresses.filter(
              (x) => x.id !== btn.dataset.delete
            );

            if (
              addresses.length &&
              !addresses.some((x) => x.default)
            ) {
              addresses[0].default = true;
            }

            persist();
            render();
          });
        });

      list.querySelectorAll('[data-default]')
        .forEach((btn) => {
          btn.addEventListener('click', () => {
            addresses.forEach((x) => {
              x.default = x.id === btn.dataset.default;
            });

            persist();
            render();
          });
        });
    }

    function openForm(id = null) {
      editing = id;
      form.reset();

      form.querySelectorAll('[aria-invalid]')
        .forEach((x) => x.removeAttribute('aria-invalid'));

      form.querySelectorAll('.portal-field-error')
        .forEach((x) => x.textContent = '');

      $('address-feedback').textContent = '';

      $('address-form-title').textContent = id
        ? 'Editar dirección'
        : 'Nueva dirección';

      if (id) {
        const x = addresses.find((y) => y.id === id);
        if (!x) return;

        for (const name of [
          'label',
          'recipient',
          'province',
          'canton',
          'line',
          'phone'
        ]) {
          form.elements[name].value = x[name];
        }

        $('address-default').checked = x.default;
      } else {
        $('address-default').checked =
          addresses.length === 0;
      }

      form.hidden = false;
      form.scrollIntoView({
        behavior: 'smooth',
        block: 'start'
      });

      $('address-label').focus();
    }

    $('address-add').addEventListener('click', () => {
      openForm();
    });

    $('address-cancel').addEventListener('click', () => {
      form.hidden = true;
      editing = null;
    });

    form.addEventListener('submit', (e) => {
      e.preventDefault();

      let ok = true;
      const data = {};

      for (const name of [
        'label',
        'recipient',
        'province',
        'canton',
        'line',
        'phone'
      ]) {
        const input = form.elements[name];
        const value = input.value.trim();

        let error = !value
          ? 'Este campo es obligatorio.'
          : '';

        if (
          name === 'phone' &&
          value.replace(/\D/g, '').length < 8
        ) {
          error = 'Ingresá al menos 8 dígitos.';
        }

        if (!check(input, error)) ok = false;

        data[name] = value;
      }

      if (!ok) {
        form.querySelector('[aria-invalid="true"]')?.focus();
        return;
      }

      data.id = editing || ('demo-' + Date.now());
      data.default = $('address-default').checked;

      if (data.default) {
        addresses.forEach((x) => {
          x.default = false;
        });
      }

      const index = addresses.findIndex(
        (x) => x.id === editing
      );

      if (index >= 0) {
        addresses[index] = data;
      } else {
        addresses.push(data);
      }

      if (
        addresses.length &&
        !addresses.some((x) => x.default)
      ) {
        addresses[0].default = true;
      }

      persist();

      form.hidden = true;
      editing = null;

      render();
    });

    render();
  }
})();
