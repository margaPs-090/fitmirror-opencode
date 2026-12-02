-- Esquema de FitMirror AI. Se ejecuta automáticamente la primera vez que arranca PostgreSQL.
CREATE TABLE IF NOT EXISTS tiendas (
    id             SERIAL PRIMARY KEY,
    nombre         VARCHAR(100) NOT NULL UNIQUE,
    sitio_web      VARCHAR(200) NOT NULL,
    sector         VARCHAR(60)  NOT NULL,
    plan           VARCHAR(20)  NOT NULL DEFAULT 'basico'
                   CHECK (plan IN ('basico', 'pro', 'enterprise')),
    contacto_email VARCHAR(120) NOT NULL,
    activa         BOOLEAN      NOT NULL DEFAULT TRUE,
    creado_en      TIMESTAMPTZ  NOT NULL DEFAULT now()
);

-- Usuarios de la demo: sin autenticación, se identifican por email.
CREATE TABLE IF NOT EXISTS usuarios (
    id        SERIAL PRIMARY KEY,
    nombre    VARCHAR(80)  NOT NULL,
    email     VARCHAR(120) NOT NULL UNIQUE,
    creado_en TIMESTAMPTZ  NOT NULL DEFAULT now()
);

-- Perfil de medidas actual del usuario (uno por usuario).
CREATE TABLE IF NOT EXISTS perfiles (
    id                SERIAL PRIMARY KEY,
    usuario_id        INTEGER NOT NULL UNIQUE REFERENCES usuarios(id) ON DELETE CASCADE,
    altura_cm         NUMERIC(5, 1) NOT NULL CHECK (altura_cm BETWEEN 140 AND 220),
    pecho_cm          NUMERIC(5, 1) NOT NULL CHECK (pecho_cm BETWEEN 50 AND 200),
    cintura_cm        NUMERIC(5, 1) NOT NULL CHECK (cintura_cm BETWEEN 40 AND 200),
    cadera_cm         NUMERIC(5, 1) NOT NULL CHECK (cadera_cm BETWEEN 50 AND 200),
    ajuste_preferido  VARCHAR(10) NOT NULL DEFAULT 'regular'
                      CHECK (ajuste_preferido IN ('ajustado', 'regular', 'holgado')),
    actualizado_en    TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Tabla de tallas de cada tienda/marca.
CREATE TABLE IF NOT EXISTS tablas_tallas (
    id           SERIAL PRIMARY KEY,
    tienda_id    INTEGER NOT NULL REFERENCES tiendas(id) ON DELETE CASCADE,
    nombre_talla VARCHAR(10) NOT NULL,
    orden        INTEGER NOT NULL,
    pecho_min    NUMERIC(5, 1) NOT NULL,
    pecho_max    NUMERIC(5, 1) NOT NULL,
    cintura_min  NUMERIC(5, 1) NOT NULL,
    cintura_max  NUMERIC(5, 1) NOT NULL,
    cadera_min   NUMERIC(5, 1) NOT NULL,
    cadera_max   NUMERIC(5, 1) NOT NULL,
    UNIQUE (tienda_id, nombre_talla),
    CHECK (pecho_min <= pecho_max),
    CHECK (cintura_min <= cintura_max),
    CHECK (cadera_min <= cadera_max)
);

-- Historial de recomendaciones con snapshot de las medidas usadas.
CREATE TABLE IF NOT EXISTS recomendaciones (
    id             SERIAL PRIMARY KEY,
    usuario_id     INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    tienda_id      INTEGER NOT NULL REFERENCES tiendas(id) ON DELETE CASCADE,
    tabla_talla_id INTEGER REFERENCES tablas_tallas(id) ON DELETE SET NULL,
    talla          VARCHAR(10) NOT NULL,
    ajuste         VARCHAR(10) NOT NULL
                   CHECK (ajuste IN ('ajustado', 'regular', 'holgado')),
    altura_cm      NUMERIC(5, 1) NOT NULL,
    pecho_cm       NUMERIC(5, 1) NOT NULL,
    cintura_cm     NUMERIC(5, 1) NOT NULL,
    cadera_cm      NUMERIC(5, 1) NOT NULL,
    confianza      NUMERIC(3, 2) NOT NULL CHECK (confianza BETWEEN 0 AND 1),
    creado_en      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_recomendaciones_usuario_fecha
    ON recomendaciones (usuario_id, creado_en DESC);

INSERT INTO tiendas (nombre, sitio_web, sector, plan, contacto_email, activa) VALUES
  ('Urbanthread',   'https://urbanthread.example',   'Moda urbana',    'pro',        'integraciones@urbanthread.example', TRUE),
  ('Sastrería Lume','https://sastrerialume.example', 'Moda formal',    'basico',     'hola@sastrerialume.example',        TRUE),
  ('Peak Active',   'https://peakactive.example',    'Ropa deportiva', 'enterprise', 'tech@peakactive.example',           TRUE),
  ('Nube Kids',     'https://nubekids.example',      'Moda infantil',  'basico',     'info@nubekids.example',             FALSE)
ON CONFLICT (nombre) DO NOTHING;

-- Tablas de tallas de ejemplo: cada marca usa rangos ligeramente distintos.
INSERT INTO tablas_tallas (tienda_id, nombre_talla, orden, pecho_min, pecho_max, cintura_min, cintura_max, cadera_min, cadera_max)
SELECT t.id, v.nombre_talla, v.orden, v.pecho_min, v.pecho_max, v.cintura_min, v.cintura_max, v.cadera_min, v.cadera_max
FROM (VALUES
  ('Urbanthread', 'XS', 1, 78, 85, 62, 69, 84, 91),
  ('Urbanthread', 'S',  2, 85, 92, 69, 76, 91, 98),
  ('Urbanthread', 'M',  3, 92, 99, 76, 83, 98, 105),
  ('Urbanthread', 'L',  4, 99, 106, 83, 90, 105, 112),
  ('Urbanthread', 'XL', 5, 106, 114, 90, 98, 112, 120),
  ('Urbanthread', 'XXL',6, 114, 124, 98, 108, 120, 130),
  ('Sastrería Lume', 'XS', 1, 80, 88, 64, 72, 86, 94),
  ('Sastrería Lume', 'S',  2, 88, 96, 72, 80, 94, 102),
  ('Sastrería Lume', 'M',  3, 96, 104, 80, 88, 102, 110),
  ('Sastrería Lume', 'L',  4, 104, 112, 88, 96, 110, 118),
  ('Sastrería Lume', 'XL', 5, 112, 120, 96, 104, 118, 126),
  ('Sastrería Lume', 'XXL',6, 120, 130, 104, 114, 126, 136),
  ('Peak Active', 'XS', 1, 84, 92, 68, 76, 88, 96),
  ('Peak Active', 'S',  2, 92, 100, 76, 84, 96, 104),
  ('Peak Active', 'M',  3, 100, 108, 84, 92, 104, 112),
  ('Peak Active', 'L',  4, 108, 116, 92, 100, 112, 120),
  ('Peak Active', 'XL', 5, 116, 124, 100, 108, 120, 128),
  ('Peak Active', 'XXL',6, 124, 134, 108, 118, 128, 138),
  ('Nube Kids', '4',  1, 54, 60, 50, 54, 58, 64),
  ('Nube Kids', '6',  2, 60, 66, 54, 58, 64, 70),
  ('Nube Kids', '8',  3, 66, 72, 58, 62, 70, 76),
  ('Nube Kids', '10', 4, 72, 78, 62, 66, 76, 82),
  ('Nube Kids', '12', 5, 78, 84, 66, 70, 82, 88),
  ('Nube Kids', '14', 6, 84, 90, 70, 74, 88, 94)
) AS v(tienda, nombre_talla, orden, pecho_min, pecho_max, cintura_min, cintura_max, cadera_min, cadera_max)
JOIN tiendas t ON t.nombre = v.tienda
ON CONFLICT (tienda_id, nombre_talla) DO NOTHING;
