
/* SILKROAD · Panel de cuenta.
   Mis citas y Mis pedidos leen datos reales de la API. */

(() => {
  'use strict';

  const page = document.body.dataset.portalPage;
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

  // Las pantallas de la cuenta necesitan sesión iniciada.
  const api = window.SilkRoadAPI;
  if ((page === 'mis-citas' || page === 'mis-pedidos') && !api.haySesion()) {
    api.pedirSesion();
    return;
  }

  const estadoCita = {
    confirmada: 'Confirmada',
    cancelada: 'Cancelada',
    completada: 'Completada'
  };

  if (page === 'mis-citas') {
    // Datos reales: GET /citas/mias (RF-10).
    function card(x, isHistory) {
      const d = new Date(x.inicio);

      const month = new Intl.DateTimeFormat('es-CR', {
        month: 'short', timeZone: 'America/Costa_Rica'
      }).format(d).replace('.', '').toUpperCase();

      const day = new Intl.DateTimeFormat('es-CR', {
        day: '2-digit', timeZone: 'America/Costa_Rica'
      }).format(d);

      const when = new Intl.DateTimeFormat('es-CR', {
        weekday: 'short', day: 'numeric', month: 'short', year: 'numeric',
        timeZone: 'America/Costa_Rica'
      }).format(d);

      const minutes = Math.round((new Date(x.fin) - d) / 60000);
      const less24 = !isHistory && d.getTime() - Date.now() < 24 * 3600000;
      const status = estadoCita[x.estado] || x.estado;
      const cls = x.estado === 'cancelada' ? 'warn' : x.estado === 'completada' ? 'neutral' : 'ok';

      const actions = isHistory
        ? `<a class="portal-outline" href="/reservar/?servicio=${x.servicio.id}">Reservar de nuevo</a>`
        : `
          <button type="button" class="portal-quiet" data-cancelar="${x.id}"
            ${less24 ? 'disabled' : ''}>Cancelar</button>
          ${less24
            ? `<small class="portal-disabled-note">Faltan menos de 24 h. Escribinos para cambiarla.</small>`
            : ''}
        `;

      return `
        <article class="portal-card">
          <div class="portal-card-main">
            <div class="portal-date">
              <small>${month}</small>
              <strong>${day}</strong>
            </div>
            <div class="portal-card-info">
              <div class="portal-card-title">
                <h2>${escapeHTML(x.servicio.nombre)}</h2>
                <span class="portal-status ${cls}">${escapeHTML(status)}</span>
              </div>
              <div class="portal-card-meta">
                <span>◷ ${escapeHTML(when)} · ${escapeHTML(api.hora(x.inicio))} (${minutes} min)</span>
                <span>♙ ${x.especialista ? 'Especialista asignada' : 'Especialista por asignar'}</span>
              </div>
            </div>
          </div>
          <div class="portal-card-actions">${actions}</div>
        </article>
      `;
    }

    async function loadAppointments() {
      const result = await api.solicitar('GET', '/citas/mias?page_size=100');
      if (!result.ok) {
        $('appointment-upcoming').innerHTML = '<p>No se pudieron cargar tus citas.</p>';
        return;
      }
      const upcoming = [];
      const history = [];
      for (const cita of result.datos.resultados) {
        const future = new Date(cita.inicio).getTime() > Date.now();
        if (cita.estado === 'confirmada' && future) {
          upcoming.push(cita);
        } else {
          history.push(cita);
        }
      }
      upcoming.sort((a, b) => new Date(a.inicio) - new Date(b.inicio));

      let upcomingHtml = '';
      for (const cita of upcoming) upcomingHtml += card(cita, false);
      let historyHtml = '';
      for (const cita of history) historyHtml += card(cita, true);

      $('appointment-upcoming').innerHTML = upcomingHtml || '<p>No tenés citas próximas.</p>';
      $('appointment-history').innerHTML = historyHtml || '<p>Todavía no hay historial.</p>';

      document.querySelectorAll('[data-cancelar]').forEach((btn) => {
        btn.addEventListener('click', async () => {
          if (!window.confirm('¿Cancelar esta cita? El horario quedará libre para otras personas.')) return;
          const r = await api.solicitar('POST', '/citas/' + btn.dataset.cancelar + '/cancelar');
          if (!r.ok) {
            alert(api.mensajeError(r, 'No se pudo cancelar la cita.'));
          }
          loadAppointments();
        });
      });
    }

    loadAppointments();
  }

  // ===============================
  // MIS PEDIDOS
  // ===============================

  const estadoPedido = {
    pendiente_pago: 'Pendiente de pago',
    pagado: 'Pagado',
    en_preparacion: 'En preparación',
    enviado: 'En camino',
    entregado: 'Entregado',
    cancelado: 'Cancelado'
  };

  if (page === 'mis-pedidos') {
    // Datos reales: GET /pedidos y GET /pedidos/{id} (RF-17).
    function card(x) {
      const finished = x.estado === 'entregado' || x.estado === 'cancelado';
      const names = [];
      for (const linea of x.lineas) {
        names.push(linea.cantidad + ' × ' + linea.nombre);
      }
      return `
        <article class="portal-card">
          <div class="portal-card-info">
            <div class="portal-card-title">
              <h2>Pedido #${x.id}</h2>
              <span class="portal-status ${finished ? 'ok' : 'warn'}">
                ${escapeHTML(estadoPedido[x.estado] || x.estado)}
              </span>
            </div>
            <div class="portal-order-meta">
              Total: <strong>${api.colones(x.total)}</strong>
              (envío ${api.colones(x.envio)})
            </div>
            <p class="portal-order-products">${escapeHTML(names.join(' · ') || 'Sin líneas')}</p>
          </div>
          <div class="portal-card-actions">
            <button type="button" class="portal-outline" data-order="${x.id}">Ver detalle</button>
          </div>
        </article>
      `;
    }

    async function loadOrders() {
      const result = await api.solicitar('GET', '/pedidos?page_size=100');
      if (!result.ok) {
        $('orders-current').innerHTML = '<p>No se pudieron cargar tus pedidos.</p>';
        return;
      }
      let current = '';
      let history = '';
      for (const pedido of result.datos.resultados) {
        if (pedido.estado === 'entregado' || pedido.estado === 'cancelado') {
          history += card(pedido);
        } else {
          current += card(pedido);
        }
      }
      $('orders-current').innerHTML = current || '<p>No tenés pedidos en curso.</p>';
      $('orders-history').innerHTML = history || '<p>Todavía no hay historial.</p>';

      document.querySelectorAll('[data-order]').forEach((btn) => {
        btn.addEventListener('click', async () => {
          const r = await api.solicitar('GET', '/pedidos/' + btn.dataset.order);
          if (!r.ok) {
            alert(api.mensajeError(r, 'No se pudo cargar el pedido.'));
            return;
          }
          const lines = [];
          for (const h of r.datos.historial || []) {
            lines.push('· ' + (estadoPedido[h.estado_nuevo] || h.estado_nuevo || '') + (h.fecha ? ' (' + new Date(h.fecha).toLocaleString('es-CR') + ')' : ''));
          }
          alert(
            'Pedido #' + r.datos.id + '\n' +
            'Estado: ' + (estadoPedido[r.datos.estado] || r.datos.estado) + '\n' +
            'Total: ' + api.colones(r.datos.total) +
            (lines.length ? '\n\nHistorial:\n' + lines.join('\n') : '')
          );
        });
      });
    }

    loadOrders();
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
