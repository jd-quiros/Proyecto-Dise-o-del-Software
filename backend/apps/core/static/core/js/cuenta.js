
/* ==========================================
   SILKROAD ESTÉTICA - CUENTA

   Validaciones de frontend.
   No realiza autenticación ni envía correos.
   ========================================== */

(() => {
    "use strict";

    const $ = (id) => document.getElementById(id);

    const emailValido = (valor) =>
        /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(valor);

    const soloDigitos = (valor) =>
        valor.replace(/\D/g, "");

    /* ==========================================
       MOSTRAR ERRORES
       ========================================== */

    function mostrarError(input, mensaje) {
        const campo = input.closest(".account-field");
        const salida = $(input.id + "-error");

        if (campo) {
            campo.classList.toggle(
                "is-invalid",
                Boolean(mensaje)
            );
        }

        input.setAttribute(
            "aria-invalid",
            String(Boolean(mensaje))
        );

        if (salida) {
            salida.textContent = mensaje || "";
        }

        return !mensaje;
    }

    function mensajeEstado(id, mensaje) {
        const salida = $(id);

        if (!salida) return;

        salida.textContent = mensaje;
        salida.hidden = false;
        salida.classList.add("is-info");
    }

    /* ==========================================
       VALIDAR CORREO ELECTRÓNICO
       ========================================== */

    function validarCorreo(input) {
        const valor = input.value.trim();

        if (!valor) {
            return mostrarError(
                input,
                "Ingresá tu correo electrónico."
            );
        }

        if (!emailValido(valor)) {
            return mostrarError(
                input,
                "Ingresá un correo válido, por ejemplo nombre@correo.com."
            );
        }

        return mostrarError(input, "");
    }

    /* ==========================================
       VALIDACIONES EN TIEMPO REAL
       ========================================== */

    function registrarValidacionEnVivo(ids, validar) {
        ids.forEach((id) => {
            const input = $(id);

            if (!input) return;

            input.addEventListener("input", () => {
                if (
                    input.getAttribute("aria-invalid") === "true"
                ) {
                    validar(input);
                }
            });
        });
    }

    /* ==========================================
       INICIO DE SESIÓN
       ========================================== */

    const login = $("login-form");

    if (login) {
        const email = $("login-email");
        const password = $("login-password");

        registrarValidacionEnVivo(
            ["login-email"],
            validarCorreo
        );

        registrarValidacionEnVivo(
            ["login-password"],
            (input) => mostrarError(
                input,
                input.value
                    ? ""
                    : "Ingresá tu contraseña."
            )
        );

        login.addEventListener("submit", (evento) => {
            evento.preventDefault();

            const correoCorrecto = validarCorreo(email);

            const claveCorrecta = mostrarError(
                password,
                password.value
                    ? ""
                    : "Ingresá tu contraseña."
            );

            if (!correoCorrecto || !claveCorrecta) {
                login.querySelector(
                    '[aria-invalid="true"]'
                )?.focus();

                return;
            }

            mensajeEstado(
                "login-status",
                "Formulario válido. El inicio de sesión real estará disponible cuando se conecte con Django. No se enviaron las credenciales."
            );
        });
    }

    /* ==========================================
       CREAR CUENTA
       ========================================== */

    const register = $("register-form");

    if (register) {
        const first = $("register-firstname");
        const last = $("register-lastname");
        const email = $("register-email");
        const phone = $("register-phone");
        const password = $("register-password");
        const policy = $("register-policy");
        const alert = $("register-alert");

        /* VALIDAR NOMBRE Y APELLIDOS */

        const validarNombre = (input) => mostrarError(
            input,
            input.value.trim().length >= 2
                ? ""
                : "Ingresá al menos 2 caracteres."
        );

        /* VALIDAR TELÉFONO */

        const validarTelefono = (input) => {
            const digitos = soloDigitos(input.value);

            return mostrarError(
                input,
                digitos.length >= 8 &&
                digitos.length <= 15
                    ? ""
                    : "Ingresá un teléfono válido (8 a 15 dígitos)."
            );
        };

        /* VALIDAR CONTRASEÑA */

        const validarClave = (input) => mostrarError(
            input,
            input.value.length >= 8 &&
            /[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]/.test(input.value) &&
            /\d/.test(input.value)
                ? ""
                : "Usá al menos 8 caracteres, con una letra y un número."
        );

        /* VALIDAR POLÍTICA DE PRIVACIDAD */

        const validarPolitica = () => {
            $("register-policy-error").textContent =
                policy.checked
                    ? ""
                    : "Debés aceptar la política de privacidad para continuar.";

            policy.setAttribute(
                "aria-invalid",
                String(!policy.checked)
            );

            return policy.checked;
        };

        /* VALIDACIÓN MIENTRAS SE ESCRIBE */

        [first, last].forEach((input) => {
            input.addEventListener("input", () => {
                if (
                    input.getAttribute("aria-invalid") === "true"
                ) {
                    validarNombre(input);
                }
            });
        });

        registrarValidacionEnVivo(
            ["register-email"],
            validarCorreo
        );

        registrarValidacionEnVivo(
            ["register-phone"],
            validarTelefono
        );

        registrarValidacionEnVivo(
            ["register-password"],
            validarClave
        );

        policy.addEventListener(
            "change",
            validarPolitica
        );

        /* ENVIAR FORMULARIO */

        register.addEventListener("submit", (evento) => {
            evento.preventDefault();

            const validaciones = [
                validarNombre(first),
                validarNombre(last),
                validarCorreo(email),
                validarTelefono(phone),
                validarClave(password),
                validarPolitica()
            ];

            if (validaciones.includes(false)) {
                alert.hidden = false;

                register.querySelector(
                    '[aria-invalid="true"]'
                )?.focus();

                $("register-status").hidden = true;

                return;
            }

            alert.hidden = true;

            mensajeEstado(
                "register-status",
                "Los datos cumplen las validaciones del formulario. La creación real de cuentas está pendiente de integración con Django. No se guardaron datos ni contraseñas."
            );
        });
    }

    /* ==========================================
       RECUPERAR CONTRASEÑA
       ========================================== */

    const recover = $("recover-form");

    if (recover) {
        const email = $("recover-email");

        registrarValidacionEnVivo(
            ["recover-email"],
            validarCorreo
        );

        recover.addEventListener("submit", (evento) => {
            evento.preventDefault();

            if (!validarCorreo(email)) {
                email.focus();
                return;
            }

            mensajeEstado(
                "recover-status",
                "Correo válido. El envío de enlaces todavía no está conectado al backend; no se ha enviado ningún correo."
            );
        });
    }
})();
