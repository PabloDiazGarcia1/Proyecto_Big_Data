-- BolsilloUni · Esquema de base de datos (borrador)

-- ---------- CAPA CRUDA (la rellena la ingesta) ----------
CREATE TABLE IF NOT EXISTS raw_ipc (
  id             BIGSERIAL PRIMARY KEY,
  fuente         TEXT        NOT NULL DEFAULT 'ine',
  fecha_ingesta  TIMESTAMPTZ NOT NULL DEFAULT now(),
  payload        JSONB       NOT NULL
);

CREATE TABLE IF NOT EXISTS raw_precio_luz (
  id             BIGSERIAL PRIMARY KEY,
  fuente         TEXT        NOT NULL DEFAULT 'ree',
  fecha_ingesta  TIMESTAMPTZ NOT NULL DEFAULT now(),
  payload        JSONB       NOT NULL
);

-- ---------- CAPA LIMPIA (la rellena Spark) ----------
CREATE TABLE IF NOT EXISTS ipc (
  fecha      DATE    NOT NULL,
  grupo      TEXT    NOT NULL,
  provincia  TEXT    NOT NULL,
  valor      NUMERIC NOT NULL,
  PRIMARY KEY (fecha, grupo, provincia)
);

CREATE TABLE IF NOT EXISTS ipc_variacion (
  fecha           DATE NOT NULL,
  grupo           TEXT NOT NULL,
  provincia       TEXT NOT NULL,
  var_mensual     NUMERIC,
  var_interanual  NUMERIC,
  media_movil_3m  NUMERIC,
  PRIMARY KEY (fecha, grupo, provincia)
);

CREATE TABLE IF NOT EXISTS precio_luz (
  fecha_hora  TIMESTAMPTZ NOT NULL PRIMARY KEY,
  precio_mwh  NUMERIC     NOT NULL
);

-- ---------- ÍNDICES ----------
CREATE INDEX IF NOT EXISTS idx_ipc_grupo_prov_fecha
  ON ipc (grupo, provincia, fecha DESC);

CREATE INDEX IF NOT EXISTS idx_ipcvar_grupo_prov_fecha
  ON ipc_variacion (grupo, provincia, fecha DESC);