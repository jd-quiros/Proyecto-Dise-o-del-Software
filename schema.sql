-- SilkRoad Estética: esquema basado en SilkRoad_ER_revisado.svg
-- Motor: MySQL 8.0+ / InnoDB. Ejecutar una vez en una base nueva.
-- Exactamente 60 registros ficticios en 26 tablas; no hay DROP ni desactivación de claves foráneas.
-- Tipos, longitudes y estados textuales son decisiones de implementación: el diagrama no los especifica.
-- Las contraseñas de demostración usan scrypt; adaptar su formato al backend antes de utilizarlas.
-- CONFIGURACION_HORARIO conserva dos filas porque el diagrama admite varias configuraciones.
CREATE DATABASE IF NOT EXISTS silkroad CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE silkroad;
SET NAMES utf8mb4;

CREATE TABLE `ROL` (
  `id_rol` BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `nombre` VARCHAR(255) NOT NULL UNIQUE,
  `descripcion` TEXT NOT NULL
) ENGINE=InnoDB;

CREATE TABLE `USUARIO` (
  `id_usuario` BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `id_rol` BIGINT NOT NULL,
  `nombre` VARCHAR(255) NOT NULL,
  `apellido` VARCHAR(255) NOT NULL,
  `correo` VARCHAR(255) NOT NULL UNIQUE,
  `password_hash` VARCHAR(255) NOT NULL,
  `telefono` VARCHAR(255) NOT NULL,
  `activo` BOOLEAN NOT NULL,
  `fecha_registro` DATETIME NOT NULL,
  FOREIGN KEY (`id_rol`) REFERENCES `ROL` (`id_rol`) ON UPDATE RESTRICT ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE `TOKEN_RECUPERACION` (
  `id_token` BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `id_usuario` BIGINT NOT NULL,
  `hash_token` VARCHAR(255) NOT NULL UNIQUE,
  `vence_en` DATETIME NOT NULL,
  `usado_en` DATETIME NULL,
  `creado_en` DATETIME NOT NULL,
  FOREIGN KEY (`id_usuario`) REFERENCES `USUARIO` (`id_usuario`) ON UPDATE RESTRICT ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE `CONFIGURACION_HORARIO` (
  `id` BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `fuente` TEXT NOT NULL,
  `intervalo_minutos` INT NOT NULL,
  `actualizado_por` BIGINT NOT NULL,
  `actualizado_en` DATETIME NOT NULL,
  FOREIGN KEY (`actualizado_por`) REFERENCES `USUARIO` (`id_usuario`) ON UPDATE RESTRICT ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE `HORARIO_ATENCION` (
  `id_horario` BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `dia_semana` INT NOT NULL,
  `hora_inicio` TIME NOT NULL,
  `hora_fin` TIME NOT NULL,
  `activo` BOOLEAN NOT NULL
) ENGINE=InnoDB;

CREATE TABLE `BLOQUEO_AGENDA` (
  `id_bloqueo` BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `fecha_inicio` DATETIME NOT NULL,
  `fecha_fin` DATETIME NOT NULL,
  `motivo` TEXT NOT NULL,
  `tipo` VARCHAR(255) NOT NULL,
  `origen` VARCHAR(255) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE `CATEGORIA_SERVICIO` (
  `id_categoria_servicio` BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `nombre` VARCHAR(255) NOT NULL,
  `descripcion` TEXT NOT NULL,
  `estado` VARCHAR(255) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE `SERVICIO` (
  `id_servicio` BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `id_categoria_servicio` BIGINT NOT NULL,
  `nombre` VARCHAR(255) NOT NULL,
  `descripcion` TEXT NOT NULL,
  `precio` DECIMAL(12,2) NOT NULL,
  `duracion_minutos` INT NOT NULL,
  `activo` BOOLEAN NOT NULL,
  FOREIGN KEY (`id_categoria_servicio`) REFERENCES `CATEGORIA_SERVICIO` (`id_categoria_servicio`) ON UPDATE RESTRICT ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE `ESPECIALISTA_SERVICIO` (
  `id_especialista_servicio` BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `id_especialista` BIGINT NOT NULL,
  `id_servicio` BIGINT NOT NULL,
  UNIQUE (`id_especialista`, `id_servicio`),
  FOREIGN KEY (`id_especialista`) REFERENCES `USUARIO` (`id_usuario`) ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (`id_servicio`) REFERENCES `SERVICIO` (`id_servicio`) ON UPDATE RESTRICT ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE `CITA` (
  `id_cita` BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `id_cliente` BIGINT NOT NULL,
  `id_especialista` BIGINT NULL,
  `id_servicio` BIGINT NOT NULL,
  `fecha_inicio` DATETIME NOT NULL,
  `fecha_fin` DATETIME NOT NULL,
  `estado` VARCHAR(255) NOT NULL,
  `fecha_creacion` DATETIME NOT NULL,
  `fecha_actualizacion` DATETIME NOT NULL,
  FOREIGN KEY (`id_cliente`) REFERENCES `USUARIO` (`id_usuario`) ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (`id_especialista`) REFERENCES `USUARIO` (`id_usuario`) ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (`id_servicio`) REFERENCES `SERVICIO` (`id_servicio`) ON UPDATE RESTRICT ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE `NOTIFICACION` (
  `id_notificacion` BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `id_usuario` BIGINT NULL,
  `tipo` VARCHAR(255) NOT NULL,
  `canal` VARCHAR(255) NOT NULL,
  `destinatario` VARCHAR(255) NOT NULL,
  `estado` VARCHAR(255) NOT NULL,
  `intentos` INT NOT NULL,
  `fecha_envio` DATETIME NOT NULL,
  `referencia_entidad` VARCHAR(255) NOT NULL,
  FOREIGN KEY (`id_usuario`) REFERENCES `USUARIO` (`id_usuario`) ON UPDATE RESTRICT ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE `AUDITORIA` (
  `id_auditoria` BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `id_usuario` BIGINT NULL,
  `entidad` VARCHAR(255) NOT NULL,
  `accion` VARCHAR(255) NOT NULL,
  `identificador_registro` VARCHAR(255) NOT NULL,
  `datos_anteriores` TEXT NOT NULL,
  `datos_nuevos` TEXT NOT NULL,
  `fecha` DATETIME NOT NULL,
  FOREIGN KEY (`id_usuario`) REFERENCES `USUARIO` (`id_usuario`) ON UPDATE RESTRICT ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE `CARRITO` (
  `id_carrito` BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `id_usuario` BIGINT NOT NULL,
  `estado` VARCHAR(255) NOT NULL,
  `fecha_creacion` DATETIME NOT NULL,
  `fecha_actualizacion` DATETIME NOT NULL,
  FOREIGN KEY (`id_usuario`) REFERENCES `USUARIO` (`id_usuario`) ON UPDATE RESTRICT ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE `DIRECCION` (
  `id_direccion` BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `id_usuario` BIGINT NOT NULL,
  `provincia` VARCHAR(255) NOT NULL,
  `canton` VARCHAR(255) NOT NULL,
  `distrito` VARCHAR(255) NOT NULL,
  `detalle` TEXT NOT NULL,
  `es_principal` BOOLEAN NOT NULL,
  `estado` VARCHAR(255) NOT NULL,
  FOREIGN KEY (`id_usuario`) REFERENCES `USUARIO` (`id_usuario`) ON UPDATE RESTRICT ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE `PEDIDO` (
  `id_pedido` BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `id_usuario` BIGINT NOT NULL,
  `id_direccion` BIGINT NOT NULL,
  `fecha_pedido` DATETIME NOT NULL,
  `estado` VARCHAR(255) NOT NULL,
  `subtotal` DECIMAL(12,2) NOT NULL,
  `impuestos` DECIMAL(12,2) NOT NULL,
  `costo_envio` DECIMAL(12,2) NOT NULL,
  `total` DECIMAL(12,2) NOT NULL,
  `metodo_pago` VARCHAR(255) NOT NULL,
  `direccion_snapshot` TEXT NOT NULL,
  `clave_idempotencia` VARCHAR(255) NOT NULL UNIQUE,
  `fecha_actualizacion` DATETIME NOT NULL,
  FOREIGN KEY (`id_usuario`) REFERENCES `USUARIO` (`id_usuario`) ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (`id_direccion`) REFERENCES `DIRECCION` (`id_direccion`) ON UPDATE RESTRICT ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE `PAGO` (
  `id_pago` BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `id_pedido` BIGINT NOT NULL,
  `metodo` VARCHAR(255) NOT NULL,
  `proveedor` VARCHAR(255) NOT NULL,
  `referencia_externa` VARCHAR(255) NULL,
  `monto` DECIMAL(12,2) NOT NULL,
  `estado` VARCHAR(255) NOT NULL,
  `fecha_pago` DATETIME NOT NULL,
  `datos_respuesta` TEXT NOT NULL,
  UNIQUE (`proveedor`, `referencia_externa`),
  FOREIGN KEY (`id_pedido`) REFERENCES `PEDIDO` (`id_pedido`) ON UPDATE RESTRICT ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE `EVENTO_PAGO` (
  `id_evento` BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `id_pago` BIGINT NULL,
  `proveedor` VARCHAR(255) NOT NULL,
  `id_evento_externo` VARCHAR(255) NOT NULL,
  `tipo` VARCHAR(255) NOT NULL,
  `procesado_en` DATETIME NULL,
  `resultado` TEXT NOT NULL,
  UNIQUE (`proveedor`, `id_evento_externo`),
  FOREIGN KEY (`id_pago`) REFERENCES `PAGO` (`id_pago`) ON UPDATE RESTRICT ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE `CATEGORIA_PRODUCTO` (
  `id_categoria_producto` BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `nombre` VARCHAR(255) NOT NULL,
  `descripcion` TEXT NOT NULL,
  `estado` VARCHAR(255) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE `PRODUCTO` (
  `id_producto` BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `id_categoria_producto` BIGINT NOT NULL,
  `nombre` VARCHAR(255) NOT NULL,
  `descripcion` TEXT NOT NULL,
  `precio` DECIMAL(12,2) NOT NULL,
  `sku` VARCHAR(255) NOT NULL UNIQUE,
  `estado` VARCHAR(255) NOT NULL,
  `imagen_url` VARCHAR(255) NOT NULL,
  FOREIGN KEY (`id_categoria_producto`) REFERENCES `CATEGORIA_PRODUCTO` (`id_categoria_producto`) ON UPDATE RESTRICT ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE `INVENTARIO` (
  `id_inventario` BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `id_producto` BIGINT NOT NULL UNIQUE,
  `cantidad_disponible` INT NOT NULL,
  `cantidad_reservada` INT NOT NULL,
  `stock_minimo` INT NOT NULL,
  `version` INT NOT NULL,
  `ultima_actualizacion` DATETIME NOT NULL,
  FOREIGN KEY (`id_producto`) REFERENCES `PRODUCTO` (`id_producto`) ON UPDATE RESTRICT ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE `DETALLE_PEDIDO` (
  `id_detalle_pedido` BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `id_pedido` BIGINT NOT NULL,
  `id_producto` BIGINT NOT NULL,
  `cantidad` INT NOT NULL,
  `precio_unitario` DECIMAL(12,2) NOT NULL,
  `subtotal` DECIMAL(12,2) NOT NULL,
  `cantidad_reservada` INT NOT NULL,
  `estado_reserva` VARCHAR(255) NOT NULL,
  `reserva_vence_en` DATETIME NULL,
  FOREIGN KEY (`id_pedido`) REFERENCES `PEDIDO` (`id_pedido`) ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (`id_producto`) REFERENCES `PRODUCTO` (`id_producto`) ON UPDATE RESTRICT ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE `HISTORIAL_ESTADO_PEDIDO` (
  `id_historial` BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `id_pedido` BIGINT NOT NULL,
  `id_actor` BIGINT NULL,
  `estado_anterior` VARCHAR(255) NOT NULL,
  `estado_nuevo` VARCHAR(255) NOT NULL,
  `fecha` DATETIME NOT NULL,
  `motivo` TEXT NOT NULL,
  FOREIGN KEY (`id_pedido`) REFERENCES `PEDIDO` (`id_pedido`) ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (`id_actor`) REFERENCES `USUARIO` (`id_usuario`) ON UPDATE RESTRICT ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE `IMPORTACION_PRODUCTOS` (
  `id_importacion` BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `id_usuario` BIGINT NOT NULL,
  `nombre_archivo` VARCHAR(255) NOT NULL,
  `archivo_referencia` VARCHAR(255) NOT NULL,
  `hash_archivo` VARCHAR(255) NOT NULL,
  `total_registros` INT NOT NULL,
  `registros_validos` INT NOT NULL,
  `registros_con_error` INT NOT NULL,
  `registros_duplicados` INT NOT NULL,
  `estado` VARCHAR(255) NOT NULL,
  `fecha_inicio` DATETIME NOT NULL,
  `fecha_fin` DATETIME NOT NULL,
  FOREIGN KEY (`id_usuario`) REFERENCES `USUARIO` (`id_usuario`) ON UPDATE RESTRICT ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE `DETALLE_IMPORTACION` (
  `id_detalle_importacion` BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `id_importacion` BIGINT NOT NULL,
  `numero_fila` INT NOT NULL,
  `datos_originales` TEXT NOT NULL,
  `datos_procesados` TEXT NOT NULL,
  `mensaje_error` TEXT NOT NULL,
  `estado` VARCHAR(255) NOT NULL,
  FOREIGN KEY (`id_importacion`) REFERENCES `IMPORTACION_PRODUCTOS` (`id_importacion`) ON UPDATE RESTRICT ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE `DETALLE_CARRITO` (
  `id_detalle_carrito` BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `id_carrito` BIGINT NOT NULL,
  `id_producto` BIGINT NOT NULL,
  `cantidad` INT NOT NULL,
  `precio_unitario` DECIMAL(12,2) NOT NULL,
  UNIQUE (`id_carrito`, `id_producto`),
  FOREIGN KEY (`id_carrito`) REFERENCES `CARRITO` (`id_carrito`) ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (`id_producto`) REFERENCES `PRODUCTO` (`id_producto`) ON UPDATE RESTRICT ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE `MOVIMIENTO_INVENTARIO` (
  `id_movimiento` BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `id_inventario` BIGINT NOT NULL,
  `id_usuario` BIGINT NULL,
  `id_pedido` BIGINT NULL,
  `id_importacion` BIGINT NULL,
  `tipo` VARCHAR(255) NOT NULL,
  `cantidad_delta` INT NOT NULL,
  `motivo` TEXT NOT NULL,
  `fecha` DATETIME NOT NULL,
  `clave_operacion` VARCHAR(255) NULL UNIQUE,
  FOREIGN KEY (`id_inventario`) REFERENCES `INVENTARIO` (`id_inventario`) ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (`id_usuario`) REFERENCES `USUARIO` (`id_usuario`) ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (`id_pedido`) REFERENCES `PEDIDO` (`id_pedido`) ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (`id_importacion`) REFERENCES `IMPORTACION_PRODUCTOS` (`id_importacion`) ON UPDATE RESTRICT ON DELETE RESTRICT
) ENGINE=InnoDB;

START TRANSACTION;

-- ROL: 4 registros
INSERT INTO `ROL` (`id_rol`, `nombre`, `descripcion`) VALUES
  (1, 'Administrador', 'Rol de administrador'),
  (2, 'Cliente', 'Rol de cliente'),
  (3, 'Especialista', 'Rol de especialista');

-- USUARIO: 6 registros
INSERT INTO `USUARIO` (`id_usuario`, `id_rol`, `nombre`, `apellido`, `correo`, `password_hash`, `telefono`, `activo`, `fecha_registro`) VALUES
  (1, 1, 'Carlos', 'Zúñiga', 'usuario1@example.com', 'scrypt:16384:8:1$silkroad-demo-1$7d7b2c84968ccc3a83d93ed52544baf391f1df9075fa750278ccb6ef6bbadbf09bf2b45292b1ae26309b681e10983015875c31293e635341ef49b7df65c35910', '88000001', 1, '2026-11-13 08:00:00'),
  (2, 2, 'Ana', 'Mora', 'usuario2@example.com', 'scrypt:16384:8:1$silkroad-demo-2$7e53df65dc63fe55ffe0e7498998294bc18e234ab204146fd7393e78e684926f89c48fe8e66b495edbea63b753126ca39ce0d1c879415fca5e901bcc913126f6', '88000002', 1, '2026-11-13 08:00:00'),
  (3, 2, 'Luis', 'Vargas', 'usuario3@example.com', 'scrypt:16384:8:1$silkroad-demo-3$2cbc1d7eb96230d0dc439891df92cb362b6b2226aa86cf33688aa2e22fdc5dee331d8f924a60f6d8471f513b6b2074875beb5ab1799131a9a855e59ba65c9752', '88000003', 1, '2026-11-13 08:00:00'),
  (4, 3, 'Sofía', 'Rojas', 'usuario4@example.com', 'scrypt:16384:8:1$silkroad-demo-4$0e5ade6af895c483a3ea927b12112269bc88ba3ed268b8affebceaa4188f8a4628c4e4f0c44c99e3009fd51923de37a3f91448f6f70d7fcc777343a443e7f62d', '88000004', 1, '2026-11-13 08:00:00'),
  (5, 3, 'Diego', 'Castro', 'usuario5@example.com', 'scrypt:16384:8:1$silkroad-demo-5$8585689acb830bff60bb848208e48773236409170ab7ac321011bff56c2a469d4868c04663a0be533cbd798df70e228d62bd6209e2e263fcdaa1bc54106f743e', '88000005', 1, '2026-11-13 08:00:00'),
  (6, 4, 'Elena', 'Solís', 'usuario6@example.com', 'scrypt:16384:8:1$silkroad-demo-6$4513d2e6d0be09a84c4a66fd37afc24dd1baf4d112354a6315ec4acf50994b0e642e6b4a44ca29d72dfa087a2e10ad8930212324f8d4242947ad3e2754f7b5fb', '88000006', 1, '2026-11-13 08:00:00');

-- TOKEN_RECUPERACION: 2 registros
INSERT INTO `TOKEN_RECUPERACION` (`id_token`, `id_usuario`, `hash_token`, `vence_en`, `usado_en`, `creado_en`) VALUES
  (1, 2, '2fdaa90768b7f1efce8324d398d7fc0a6c0fa0fa3a31931f98573495aded20c5', '2026-11-14 08:00:00', NULL, '2026-11-13 08:00:00'),
  (2, 3, '9918dac1b7b137392aa2da1e22533f9465836bed52c424b612f9ad5fe6aa0dd9', '2026-11-14 08:00:00', NULL, '2026-11-13 08:00:00');

-- CONFIGURACION_HORARIO: 2 registros
INSERT INTO `CONFIGURACION_HORARIO` (`id`, `fuente`, `intervalo_minutos`, `actualizado_por`, `actualizado_en`) VALUES
  (1, 'lunes a viernes 08:00 a 17:00', 30, 1, '2026-11-13 08:00:00'),
  (2, 'sabado 09:00 a 13:00', 60, 1, '2026-11-13 08:00:00');

-- HORARIO_ATENCION: 2 registros
INSERT INTO `HORARIO_ATENCION` (`id_horario`, `dia_semana`, `hora_inicio`, `hora_fin`, `activo`) VALUES
  (1, 1, '08:00:00', '17:00:00', 1),
  (2, 2, '08:00:00', '17:00:00', 1);

-- BLOQUEO_AGENDA: 2 registros
INSERT INTO `BLOQUEO_AGENDA` (`id_bloqueo`, `fecha_inicio`, `fecha_fin`, `motivo`, `tipo`, `origen`) VALUES
  (1, '2026-12-24 00:00:00', '2026-12-24 23:59:59', 'Cierre especial', 'CIERRE', 'MANUAL'),
  (2, '2026-12-25 00:00:00', '2026-12-25 23:59:59', 'Feriado de Navidad', 'CIERRE', 'MANUAL');

-- CATEGORIA_SERVICIO: 2 registros
INSERT INTO `CATEGORIA_SERVICIO` (`id_categoria_servicio`, `nombre`, `descripcion`, `estado`) VALUES
  (1, 'Cabello', 'Servicios de cabello', 'ACTIVO'),
  (2, 'Uñas', 'Servicios de uñas', 'ACTIVO');

-- SERVICIO: 2 registros
INSERT INTO `SERVICIO` (`id_servicio`, `id_categoria_servicio`, `nombre`, `descripcion`, `precio`, `duracion_minutos`, `activo`) VALUES
  (1, 1, 'Corte de cabello', 'Corte y peinado', 10000, 60, 1),
  (2, 2, 'Manicura', 'Limpieza y esmaltado', 8000, 60, 1);

-- ESPECIALISTA_SERVICIO: 2 registros
INSERT INTO `ESPECIALISTA_SERVICIO` (`id_especialista_servicio`, `id_especialista`, `id_servicio`) VALUES
  (1, 4, 1),
  (2, 5, 2);

-- CITA: 2 registros
INSERT INTO `CITA` (`id_cita`, `id_cliente`, `id_especialista`, `id_servicio`, `fecha_inicio`, `fecha_fin`, `estado`, `fecha_creacion`, `fecha_actualizacion`) VALUES
  (1, 2, 4, 1, '2026-11-16 09:00:00', '2026-11-16 10:00:00', 'CONFIRMADA', '2026-11-13 08:00:00', '2026-11-13 08:00:00'),
  (2, 3, 5, 2, '2026-11-16 10:00:00', '2026-11-16 11:00:00', 'CONFIRMADA', '2026-11-13 08:00:00', '2026-11-13 08:00:00');

-- NOTIFICACION: 2 registros
INSERT INTO `NOTIFICACION` (`id_notificacion`, `id_usuario`, `tipo`, `canal`, `destinatario`, `estado`, `intentos`, `fecha_envio`, `referencia_entidad`) VALUES
  (1, 2, 'CONFIRMACION_CITA', 'EMAIL', 'usuario2@example.com', 'ENVIADA', 1, '2026-11-13 08:00:00', 'CITA:1'),
  (2, 3, 'CONFIRMACION_CITA', 'EMAIL', 'usuario3@example.com', 'ENVIADA', 1, '2026-11-13 08:00:00', 'CITA:2');

-- AUDITORIA: 2 registros
INSERT INTO `AUDITORIA` (`id_auditoria`, `id_usuario`, `entidad`, `accion`, `identificador_registro`, `datos_anteriores`, `datos_nuevos`, `fecha`) VALUES
  (1, 1, 'SERVICIO', 'CREAR', '1', '{}', '{"id_servicio": 1}', '2026-11-13 08:00:00'),
  (2, 1, 'SERVICIO', 'CREAR', '2', '{}', '{"id_servicio": 2}', '2026-11-13 08:00:00');

-- CARRITO: 2 registros
INSERT INTO `CARRITO` (`id_carrito`, `id_usuario`, `estado`, `fecha_creacion`, `fecha_actualizacion`) VALUES
  (1, 2, 'ACTIVO', '2026-11-13 08:00:00', '2026-11-13 08:00:00'),
  (2, 3, 'ACTIVO', '2026-11-13 08:00:00', '2026-11-13 08:00:00');

-- DIRECCION: 2 registros
INSERT INTO `DIRECCION` (`id_direccion`, `id_usuario`, `provincia`, `canton`, `distrito`, `detalle`, `es_principal`, `estado`) VALUES
  (1, 2, 'Alajuela', 'Alajuela', 'San José', 'Casa 1, 100 metros al norte del parque', 1, 'ACTIVO'),
  (2, 3, 'Heredia', 'Heredia', 'Mercedes', 'Casa 2, 100 metros al norte del parque', 1, 'ACTIVO');

-- PEDIDO: 2 registros
INSERT INTO `PEDIDO` (`id_pedido`, `id_usuario`, `id_direccion`, `fecha_pedido`, `estado`, `subtotal`, `impuestos`, `costo_envio`, `total`, `metodo_pago`, `direccion_snapshot`, `clave_idempotencia`, `fecha_actualizacion`) VALUES
  (1, 2, 1, '2026-11-13 08:00:00', 'PAGADO', 6000, 780, 2000, 8780, 'TARJETA', '{"provincia": "Alajuela", "detalle": "Casa 1, 100 metros al norte del parque"}', 'pedido-demo-1', '2026-11-13 08:00:00'),
  (2, 3, 2, '2026-11-13 08:00:00', 'PAGADO', 7000, 910, 2000, 9910, 'TARJETA', '{"provincia": "Heredia", "detalle": "Casa 2, 100 metros al norte del parque"}', 'pedido-demo-2', '2026-11-13 08:00:00');

-- PAGO: 2 registros
INSERT INTO `PAGO` (`id_pago`, `id_pedido`, `metodo`, `proveedor`, `referencia_externa`, `monto`, `estado`, `fecha_pago`, `datos_respuesta`) VALUES
  (1, 1, 'TARJETA', 'PASARELA_DEMO', 'pago-demo-1', 8780, 'APROBADO', '2026-11-13 08:00:00', '{"aprobado": true, "referencia": "pago-demo-1"}'),
  (2, 2, 'TARJETA', 'PASARELA_DEMO', 'pago-demo-2', 9910, 'APROBADO', '2026-11-13 08:00:00', '{"aprobado": true, "referencia": "pago-demo-2"}');

-- EVENTO_PAGO: 2 registros
INSERT INTO `EVENTO_PAGO` (`id_evento`, `id_pago`, `proveedor`, `id_evento_externo`, `tipo`, `procesado_en`, `resultado`) VALUES
  (1, 1, 'PASARELA_DEMO', 'evento-demo-1', 'PAGO_APROBADO', '2026-11-13 08:00:00', 'Procesado correctamente'),
  (2, 2, 'PASARELA_DEMO', 'evento-demo-2', 'PAGO_APROBADO', '2026-11-13 08:00:00', 'Procesado correctamente');

-- CATEGORIA_PRODUCTO: 2 registros
INSERT INTO `CATEGORIA_PRODUCTO` (`id_categoria_producto`, `nombre`, `descripcion`, `estado`) VALUES
  (1, 'Cuidado capilar', 'Productos de cabello', 'ACTIVO'),
  (2, 'Cuidado facial', 'Productos de rostro', 'ACTIVO');

-- PRODUCTO: 3 registros
INSERT INTO `PRODUCTO` (`id_producto`, `id_categoria_producto`, `nombre`, `descripcion`, `precio`, `sku`, `estado`, `imagen_url`) VALUES
  (1, 1, 'Champú hidratante', 'Champú hidratante de uso diario', 6000, 'SR-0001', 'ACTIVO', 'https://example.com/productos/sr-0001.jpg'),
  (2, 1, 'Acondicionador nutritivo', 'Acondicionador nutritivo de uso diario', 7000, 'SR-0002', 'ACTIVO', 'https://example.com/productos/sr-0002.jpg'),
  (3, 2, 'Limpiador facial', 'Limpiador facial de uso diario', 8000, 'SR-0003', 'ACTIVO', 'https://example.com/productos/sr-0003.jpg');

-- INVENTARIO: 3 registros
INSERT INTO `INVENTARIO` (`id_inventario`, `id_producto`, `cantidad_disponible`, `cantidad_reservada`, `stock_minimo`, `version`, `ultima_actualizacion`) VALUES
  (1, 1, 21, 0, 5, 1, '2026-11-13 08:00:00'),
  (2, 2, 22, 0, 5, 1, '2026-11-13 08:00:00'),
  (3, 3, 15, 0, 5, 1, '2026-11-13 08:00:00');

-- DETALLE_PEDIDO: 2 registros
INSERT INTO `DETALLE_PEDIDO` (`id_detalle_pedido`, `id_pedido`, `id_producto`, `cantidad`, `precio_unitario`, `subtotal`, `cantidad_reservada`, `estado_reserva`, `reserva_vence_en`) VALUES
  (1, 1, 1, 1, 6000, 6000, 0, 'CONSUMIDA', NULL),
  (2, 2, 2, 1, 7000, 7000, 0, 'CONSUMIDA', NULL);

-- HISTORIAL_ESTADO_PEDIDO: 2 registros
INSERT INTO `HISTORIAL_ESTADO_PEDIDO` (`id_historial`, `id_pedido`, `id_actor`, `estado_anterior`, `estado_nuevo`, `fecha`, `motivo`) VALUES
  (1, 1, 1, 'PENDIENTE_PAGO', 'PAGADO', '2026-11-13 08:00:00', 'Pago confirmado por pasarela'),
  (2, 2, 1, 'PENDIENTE_PAGO', 'PAGADO', '2026-11-13 08:00:00', 'Pago confirmado por pasarela');

-- IMPORTACION_PRODUCTOS: 2 registros
INSERT INTO `IMPORTACION_PRODUCTOS` (`id_importacion`, `id_usuario`, `nombre_archivo`, `archivo_referencia`, `hash_archivo`, `total_registros`, `registros_validos`, `registros_con_error`, `registros_duplicados`, `estado`, `fecha_inicio`, `fecha_fin`) VALUES
  (1, 1, 'productos_1.csv', 'importaciones/productos_1.csv', 'bb0fc56c09c5e28cb166bec1d7f5503c58ebfca38916b56c6b913161bd84a233', 1, 1, 0, 0, 'COMPLETADA', '2026-11-13 08:00:00', '2026-11-13 08:01:00'),
  (2, 1, 'productos_2.csv', 'importaciones/productos_2.csv', 'be536f5997af05237ca5085e1d6297a2fa321b6c5e1260f62affc92750490c38', 1, 1, 0, 0, 'COMPLETADA', '2026-11-13 08:00:00', '2026-11-13 08:01:00');

-- DETALLE_IMPORTACION: 2 registros
INSERT INTO `DETALLE_IMPORTACION` (`id_detalle_importacion`, `id_importacion`, `numero_fila`, `datos_originales`, `datos_procesados`, `mensaje_error`, `estado`) VALUES
  (1, 1, 2, '{"sku": "SR-0001", "cantidad": 22}', '{"id_producto": 1, "cantidad": 22}', '', 'VALIDO'),
  (2, 2, 2, '{"sku": "SR-0002", "cantidad": 23}', '{"id_producto": 2, "cantidad": 23}', '', 'VALIDO');

-- DETALLE_CARRITO: 2 registros
INSERT INTO `DETALLE_CARRITO` (`id_detalle_carrito`, `id_carrito`, `id_producto`, `cantidad`, `precio_unitario`) VALUES
  (1, 1, 1, 1, 6000),
  (2, 2, 2, 1, 7000);

-- MOVIMIENTO_INVENTARIO: 2 registros
INSERT INTO `MOVIMIENTO_INVENTARIO` (`id_movimiento`, `id_inventario`, `id_usuario`, `id_pedido`, `id_importacion`, `tipo`, `cantidad_delta`, `motivo`, `fecha`, `clave_operacion`) VALUES
  (1, 1, 1, 1, 1, 'SALIDA', -1, 'Venta de una unidad del lote importado', '2026-11-13 08:00:00', 'venta-pedido-1'),
  (2, 2, 1, 2, 2, 'SALIDA', -1, 'Venta de una unidad del lote importado', '2026-11-13 08:00:00', 'venta-pedido-2');

COMMIT;

-- Comprobación: todas las tablas deben tener registros y TOTAL debe ser 60.
SELECT 'ROL' AS tabla, COUNT(*) AS registros FROM `ROL`
UNION ALL
SELECT 'USUARIO' AS tabla, COUNT(*) AS registros FROM `USUARIO`
UNION ALL
SELECT 'TOKEN_RECUPERACION' AS tabla, COUNT(*) AS registros FROM `TOKEN_RECUPERACION`
UNION ALL
SELECT 'CONFIGURACION_HORARIO' AS tabla, COUNT(*) AS registros FROM `CONFIGURACION_HORARIO`
UNION ALL
SELECT 'HORARIO_ATENCION' AS tabla, COUNT(*) AS registros FROM `HORARIO_ATENCION`
UNION ALL
SELECT 'BLOQUEO_AGENDA' AS tabla, COUNT(*) AS registros FROM `BLOQUEO_AGENDA`
UNION ALL
SELECT 'CATEGORIA_SERVICIO' AS tabla, COUNT(*) AS registros FROM `CATEGORIA_SERVICIO`
UNION ALL
SELECT 'SERVICIO' AS tabla, COUNT(*) AS registros FROM `SERVICIO`
UNION ALL
SELECT 'ESPECIALISTA_SERVICIO' AS tabla, COUNT(*) AS registros FROM `ESPECIALISTA_SERVICIO`
UNION ALL
SELECT 'CITA' AS tabla, COUNT(*) AS registros FROM `CITA`
UNION ALL
SELECT 'NOTIFICACION' AS tabla, COUNT(*) AS registros FROM `NOTIFICACION`
UNION ALL
SELECT 'AUDITORIA' AS tabla, COUNT(*) AS registros FROM `AUDITORIA`
UNION ALL
SELECT 'CARRITO' AS tabla, COUNT(*) AS registros FROM `CARRITO`
UNION ALL
SELECT 'DIRECCION' AS tabla, COUNT(*) AS registros FROM `DIRECCION`
UNION ALL
SELECT 'PEDIDO' AS tabla, COUNT(*) AS registros FROM `PEDIDO`
UNION ALL
SELECT 'PAGO' AS tabla, COUNT(*) AS registros FROM `PAGO`
UNION ALL
SELECT 'EVENTO_PAGO' AS tabla, COUNT(*) AS registros FROM `EVENTO_PAGO`
UNION ALL
SELECT 'CATEGORIA_PRODUCTO' AS tabla, COUNT(*) AS registros FROM `CATEGORIA_PRODUCTO`
UNION ALL
SELECT 'PRODUCTO' AS tabla, COUNT(*) AS registros FROM `PRODUCTO`
UNION ALL
SELECT 'INVENTARIO' AS tabla, COUNT(*) AS registros FROM `INVENTARIO`
UNION ALL
SELECT 'DETALLE_PEDIDO' AS tabla, COUNT(*) AS registros FROM `DETALLE_PEDIDO`
UNION ALL
SELECT 'HISTORIAL_ESTADO_PEDIDO' AS tabla, COUNT(*) AS registros FROM `HISTORIAL_ESTADO_PEDIDO`
UNION ALL
SELECT 'IMPORTACION_PRODUCTOS' AS tabla, COUNT(*) AS registros FROM `IMPORTACION_PRODUCTOS`
UNION ALL
SELECT 'DETALLE_IMPORTACION' AS tabla, COUNT(*) AS registros FROM `DETALLE_IMPORTACION`
UNION ALL
SELECT 'DETALLE_CARRITO' AS tabla, COUNT(*) AS registros FROM `DETALLE_CARRITO`
UNION ALL
SELECT 'MOVIMIENTO_INVENTARIO' AS tabla, COUNT(*) AS registros FROM `MOVIMIENTO_INVENTARIO`
UNION ALL
SELECT 'TOTAL', (SELECT COUNT(*) FROM `ROL`) + (SELECT COUNT(*) FROM `USUARIO`) + (SELECT COUNT(*) FROM `TOKEN_RECUPERACION`) + (SELECT COUNT(*) FROM `CONFIGURACION_HORARIO`) + (SELECT COUNT(*) FROM `HORARIO_ATENCION`) + (SELECT COUNT(*) FROM `BLOQUEO_AGENDA`) + (SELECT COUNT(*) FROM `CATEGORIA_SERVICIO`) + (SELECT COUNT(*) FROM `SERVICIO`) + (SELECT COUNT(*) FROM `ESPECIALISTA_SERVICIO`) + (SELECT COUNT(*) FROM `CITA`) + (SELECT COUNT(*) FROM `NOTIFICACION`) + (SELECT COUNT(*) FROM `AUDITORIA`) + (SELECT COUNT(*) FROM `CARRITO`) + (SELECT COUNT(*) FROM `DIRECCION`) + (SELECT COUNT(*) FROM `PEDIDO`) + (SELECT COUNT(*) FROM `PAGO`) + (SELECT COUNT(*) FROM `EVENTO_PAGO`) + (SELECT COUNT(*) FROM `CATEGORIA_PRODUCTO`) + (SELECT COUNT(*) FROM `PRODUCTO`) + (SELECT COUNT(*) FROM `INVENTARIO`) + (SELECT COUNT(*) FROM `DETALLE_PEDIDO`) + (SELECT COUNT(*) FROM `HISTORIAL_ESTADO_PEDIDO`) + (SELECT COUNT(*) FROM `IMPORTACION_PRODUCTOS`) + (SELECT COUNT(*) FROM `DETALLE_IMPORTACION`) + (SELECT COUNT(*) FROM `DETALLE_CARRITO`) + (SELECT COUNT(*) FROM `MOVIMIENTO_INVENTARIO`);
