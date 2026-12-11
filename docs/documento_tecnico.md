# BolsilloUni · Documento técnico del proyecto

Equipo 2 · Proyecto Big Data I · Grado en Ciencia de Datos · Curso 2026-2027

## 1. Qué es BolsilloUni

BolsilloUni es un producto de datos para **estudiantes universitarios de València**, sobre todo los que vienen de fuera. Les ayuda a entender cuánto cuesta vivir estudiando en la ciudad y cómo evolucionan los precios (alimentación, electricidad, vivienda, transporte).

Los datos oficiales existen, pero están en tablas difíciles de leer. BolsilloUni los recoge, los limpia, los guarda y deja que el estudiante pregunte en lenguaje normal:

- «Tengo 900 € al mes, ¿me llega si vivo en Benimaclet?»
- «¿Cuánto ha subido el IPC de alimentación este año?»
- «¿A qué hora me sale más barato poner la lavadora?»

**ODS:** 1 (Fin de la pobreza), 4 (Educación de calidad), 8 (Trabajo decente y crecimiento económico) y 10 (Reducción de las desigualdades).

**Idea clave:** el LLM **no inventa cifras**. Siempre llama a nuestros endpoints, recibe datos reales y solo redacta la respuesta con ellos.

## 2. Qué se ve desde fuera

El usuario abre la web y encuentra tres cosas:

1. **Chat:** pregunta en lenguaje natural y recibe una respuesta basada en datos reales.
2. **Panel de gráficos:** evolución del IPC por categoría y del precio de la luz por horas.
3. **Simulador de presupuesto:** introduce ingresos y gastos mensuales y ve si llega a fin de mes.

## 3. Arquitectura

```text
INE + REE + Open Data València  →  Ingesta (Python, programada)
                                          ↓
                               PostgreSQL (datos crudos)
                                          ↓
                    Spark (limpieza, variaciones, agregados)
                                          ↓
                               PostgreSQL (datos limpios)
                                          ↓
          API FastAPI  ←→  LLM con tool calling (llama a nuestros endpoints)
                                          ↓
                Front: chat + gráficos + simulador de presupuesto
```

**Regla de oro:** el front y el LLM **nunca tocan la base de datos**. Solo hablan con los endpoints de la API.

### Servicios Docker

| Servicio | Qué hace |
|---|---|
| `postgres` | Base de datos con las series temporales |
| `ingesta` | Consulta las APIs externas de forma periódica y guarda los datos |
| `spark` (o `jupyter`) | Limpia y agrega los datos |
| `api` | FastAPI con los endpoints y el módulo del LLM |
| `front` | Interfaz web |

Todo debe arrancar con un único `docker compose up`.

## 4. Fuentes de datos (API externa)

| Fuente | Datos | Frecuencia | Uso en el producto |
|---|---|---|---|
| **INE** | IPC por grupos de gasto y provincia; índices de precios de vivienda | Mensual | Evolución de precios, inflación personal |
| **REE (REData)** | Precio horario de la electricidad | Diaria | «Mejor hora» para consumir; dato casi en tiempo real (bonus) |
| **Open Data València** | Datos por barrio | Variable | Comparar barrios (si hay tiempo) |

**Antes de nada:** cada responsable debe hacer una petición de prueba real a su API y confirmar que devuelve datos y no pide clave. Las URL y los formatos de respuesta se comprueban en la documentación oficial de cada servicio. Si una API falla, el proyecto sigue funcionando con las otras.

## 5. Flujo de datos paso a paso

1. **Ingesta** consulta INE y REE cada cierto tiempo y guarda la respuesta en tablas crudas (`raw_ipc`, `raw_precio_luz`).
2. **Spark** lee las tablas crudas, limpia (nulos, formatos de fecha, unidades, duplicados), calcula variaciones interanuales y medias móviles, y escribe tablas limpias (`ipc`, `precio_luz`, `ipc_variacion`).
3. **API** lee las tablas limpias y las sirve por endpoints en formato JSON.
4. **Front** pinta gráficos y simulador con esos endpoints.
5. **LLM** recibe la pregunta del usuario, decide qué endpoint llamar, recibe el JSON y redacta la respuesta.

## 6. Base de datos (PostgreSQL)

**Por qué PostgreSQL:** los datos son tabulares y de series temporales, el esquema es estable y necesitamos consultas agregadas por fecha y categoría. No tenemos documentos de estructura variable que justifiquen MongoDB, así que usamos una sola base de datos.

Esquema propuesto:

```sql
CREATE TABLE ipc (
  fecha      DATE NOT NULL,
  grupo      TEXT NOT NULL,     
  provincia  TEXT NOT NULL,
  valor      NUMERIC NOT NULL,  
  PRIMARY KEY (fecha, grupo, provincia)
);

CREATE TABLE ipc_variacion (
  fecha          DATE NOT NULL,
  grupo          TEXT NOT NULL,
  provincia      TEXT NOT NULL,
  var_mensual    NUMERIC,
  var_interanual NUMERIC,
  media_movil_3m NUMERIC,
  PRIMARY KEY (fecha, grupo, provincia)
);

CREATE TABLE precio_luz (
  fecha_hora  TIMESTAMPTZ NOT NULL PRIMARY KEY,
  precio_mwh  NUMERIC NOT NULL
);
```

Los nombres exactos de columnas pueden ajustarse, pero **cualquier cambio se avisa a todo el equipo** y se refleja en este documento.

## 7. Spark

Lo que hace:

- **Limpieza:** nulos, tipos, fechas, unidades, duplicados.
- **Transformación:** variación mensual e interanual del IPC, medias móviles de 3 y 12 meses.
- **Agregación:** precio medio de la luz por hora del día, por día de la semana y por mes; ranking de horas más baratas.
- **Visualizaciones:** gráficos de evolución del IPC por grupo y del precio de la luz, generados desde Spark (guardados como imágenes o como datos listos para el front).


## 8. API (FastAPI): el contrato

| Endpoint | Método | Parámetros | Devuelve |
|---|---|---|---|
| `/ipc` | GET | `grupo`, `provincia`, `desde`, `hasta` | Serie del IPC y sus variaciones |
| `/luz/hoy` | GET | (ninguno) | Precio por hora de hoy |
| `/luz/mejor-hora` | GET | `horas` (cuántas horas seguidas) | Franja más barata de hoy |
| `/presupuesto` | POST | ingresos, gastos, barrio | Saldo mensual estimado y avisos |
| `/chat` | POST | `mensaje` | Respuesta del LLM basada en datos |

Ejemplo de respuesta de `/luz/mejor-hora` (formato orientativo):

```json
{
  "fecha": "2026-12-10",
  "franja_mas_barata": { "inicio": "03:00", "fin": "05:00" },
  "precio_medio_mwh": 41.2,
  "ahorro_vs_media_pct": 38.5
}
```

Ejemplo de respuesta de `/ipc`:

```json
{
  "grupo": "Alimentos",
  "provincia": "Valencia",
  "serie": [
    { "fecha": "2026-09-01", "valor": 118.4, "var_interanual": 3.1 },
    { "fecha": "2026-10-01", "valor": 119.0, "var_interanual": 3.3 }
  ]
}
```

**Normas de la API:** nombres en español y en minúsculas, fechas en formato ISO (`AAAA-MM-DD`), errores con código HTTP correcto y un mensaje claro, y documentación automática en `/docs` (FastAPI la genera sola).

## 9. La IA: LLM con tool calling

**Cómo funciona (LLM: Gemini, mediante su API de tool calling):**

1. El usuario escribe en el chat.
2. El backend envía al LLM el mensaje junto con la **lista de herramientas** disponibles (cada una corresponde a un endpoint: `consultar_ipc`, `consultar_luz_hoy`, `mejor_hora_luz`, `simular_presupuesto`).
3. El LLM decide qué herramienta usar y con qué parámetros.
4. El backend ejecuta esa llamada contra **nuestros propios endpoints** y devuelve el JSON al LLM.
5. El LLM redacta la respuesta final usando solo esos datos.

**Reglas del prompt de sistema:**

- Responde siempre en español, claro y breve, para un estudiante.
- Usa solo datos devueltos por las herramientas. Si no hay dato, dilo.
- Si la pregunta no se puede responder con las herramientas, explica qué sí puede hacer.
- Indica siempre la fecha de los datos.

**Cosas a probar antes del 18:** pregunta sin datos disponibles, pregunta ambigua, pregunta fuera de tema, y que el LLM no invente un número cuando la herramienta falla.

Complemento opcional si sobra tiempo: previsión sencilla del IPC o del precio de la luz con un modelo de series temporales.

## 10. Front

- **Chat** conectado a `/chat`.
- **Gráficos** con datos de `/ipc` y `/luz/hoy`.
- **Simulador de presupuesto** conectado a `/presupuesto`.
- Diseño simple y legible en móvil: el público son estudiantes.

El front se desarrolla desde el primer día con **datos simulados** y se conecta a los endpoints reales cuando estén listos.

## 11. Estructura del repositorio

```text
bolsillouni/
├── docker-compose.yml
├── .env.example
├── README.md
├── ingesta/            # scripts de consumo de INE y REE
├── sql/                # esquema de la base de datos
├── spark/              # limpieza, agregados y gráficos
├── api/                # FastAPI y módulo del LLM
├── front/              # interfaz web
├── informes/           # informes de cada sesión
└── docs/               # contrato de endpoints, decisiones, este documento
```

## 12. Cómo trabajamos con Git

- Nadie trabaja directamente en `main`: cada tarea sale de la rama feat/develop, va en su propia rama y entra por pull request hacia feat/develop (`feat/ingesta`, `feat/spark-limpieza`, `feat/api-ipc`, `feat/llm-tools`, `feat/front-chat`).
- Todo entra por **pull request**. Cada persona abre **al menos 2 PR** y cada PR la revisa otro compañero de verdad (comentarios o comprobación).
- Commits pequeños y frecuentes, con mensajes que digan qué cambia: `Añade endpoint /luz/hoy`, no `cambios`.
- **Commits de todos, a lo largo de todo el proyecto**, no solo al final. El profesor revisa el historial.
- **Nunca subir claves.** Se usa `.env` (ignorado por Git) y se sube solo `.env.example`.


## 13. Riesgos y qué hacer

| Riesgo | Qué hacemos |
|---|---|
| Una API cambia de formato o cae | Guardar una muestra de datos reales en el repo para poder seguir trabajando |
| Bloques bloqueados esperando a otros | Datos simulados con el formato del contrato |
| El LLM inventa cifras | Prompt estricto y respuesta que cite siempre la fecha del dato |
| El proyecto solo funciona en un ordenador | Probar el arranque desde cero en otro equipo antes de cada hito |
| Alguien no contribuye | Se refleja en los informes y en el repositorio; avisar pronto al profesor |
