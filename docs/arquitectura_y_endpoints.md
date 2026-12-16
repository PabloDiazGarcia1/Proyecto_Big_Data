# Arquitectura y Contrato de Endpoints · BolsilloUni

## 1. Esquema de arquitectura

```mermaid
flowchart TD
    subgraph Externo [APIs Externas]
        INE[API INE\nIPC y precios vivienda]
        REE[API REE / REData\nPrecio horario electricidad]
        ODV[Open Data València\nDatos por barrio]
    end

    subgraph Docker [Docker Compose · BolsilloUni]
        ING[Servicio: ingesta\nPython programado]
        DB_RAW[(PostgreSQL · Crudo\nraw_ipc, raw_precio_luz)]
        SPK[Servicio: spark\nLimpieza, variaciones y agregados]
        DB_CLEAN[(PostgreSQL · Limpio\nipc, ipc_variacion, precio_luz)]
        API[Servicio: api · FastAPI\n/ipc, /luz/hoy, /luz/mejor-hora, /presupuesto, /chat]
        LLM((LLM con Tool Calling))
        FRONT[Servicio: front\nChat + Gráficos + Simulador]
    end

    INE --> ING
    REE --> ING
    ODV --> ING
    ING --> DB_RAW
    DB_RAW --> SPK
    SPK --> DB_CLEAN
    DB_CLEAN <--> API
    FRONT <-->|HTTP / JSON| API
    API <-->|Mensaje usuario| LLM
    LLM -.->|Invoca endpoints propios| API
```

> **Regla de oro:** ni `front` ni el `LLM` acceden directamente a PostgreSQL; toda consulta pasa por los endpoints de FastAPI.

---

## 2. Contrato de Endpoints (FastAPI)

Normas generales: nombres en español y minúsculas, fechas en formato ISO (`AAAA-MM-DD`), errores con código HTTP estándar y documentación automática en `/docs`.

| Método | Endpoint | Parámetros / Body | Descripción | Tool LLM |
| :--- | :--- | :--- | :--- | :--- |
| `GET` | `/health` | Ninguno | Comprobación de estado del servicio | No |
| `GET` | `/ipc` | Query: `grupo`, `provincia`, `desde`, `hasta` | Serie histórica del IPC y sus variaciones | `consultar_ipc` |
| `GET` | `/luz/hoy` | Ninguno | Precio horario de la electricidad para hoy | `consultar_luz_hoy` |
| `GET` | `/luz/mejor-hora` | Query: `horas` (int, por defecto `1`) | Franja horaria seguida más barata de hoy | `mejor_hora_luz` |
| `POST` | `/presupuesto` | JSON: `ingresos`, `gastos`, `barrio` | Saldo mensual estimado y avisos | `simular_presupuesto` |
| `POST` | `/chat` | JSON: `mensaje` | Orquestador conversacional conectado al LLM | — |

### Ejemplos de respuestas JSON

#### `GET /ipc?grupo=Alimentos&provincia=Valencia&desde=2026-09-01&hasta=2026-10-01`
```json
{
  "grupo": "Alimentos",
  "provincia": "Valencia",
  "serie": [
    { "fecha": "2026-09-01", "valor": 118.4, "var_mensual": 0.4, "var_interanual": 3.1, "media_movil_3m": 3.0 },
    { "fecha": "2026-10-01", "valor": 119.0, "var_mensual": 0.5, "var_interanual": 3.3, "media_movil_3m": 3.2 }
  ]
}
```

#### `GET /luz/hoy`
```json
{
  "fecha": "2026-12-04",
  "precio_medio_mwh": 68.4,
  "horas": [
    { "fecha_hora": "2026-12-04T00:00:00", "precio_mwh": 52.1 },
    { "fecha_hora": "2026-12-04T01:00:00", "precio_mwh": 45.8 }
  ]
}
```

#### `GET /luz/mejor-hora?horas=2`
```json
{
  "fecha": "2026-12-04",
  "franja_mas_barata": { "inicio": "03:00", "fin": "05:00" },
  "precio_medio_mwh": 41.2,
  "ahorro_vs_media_pct": 38.5
}
```

#### `POST /presupuesto`
* **Request:**
  ```json
  { "ingresos": 900.0, "gastos": 120.0, "barrio": "Benimaclet" }
  ```
* **Response:**
  ```json
  {
    "fecha_datos": "2026-11-01",
    "barrio": "Benimaclet",
    "ingresos": 900.0,
    "gasto_total_estimado": 835.0,
    "saldo_estimado": 65.0,
    "avisos": ["El gasto estimado supera el 90 % de tus ingresos mensuales."]
  }
  ```

#### `POST /chat`
* **Request:**
  ```json
  { "mensaje": "Tengo 900 € al mes, ¿me llega si vivo en Benimaclet?" }
  ```
* **Response:**
  ```json
  {
    "respuesta": "Con 900 € al mes en Benimaclet llegarías justo: según los datos de noviembre de 2026, el gasto estimado es de 835 € y te quedarían 65 € de margen.",
    "herramientas_usadas": ["simular_presupuesto"]
  }
  ```
### Nota sobre el gasto base fijo de `POST /presupuesto` (715 €)

El endpoint `/presupuesto` suma al parámetro `gastos` (gastos personales extra introducidos por el estudiante) un **gasto estructural base de 715 €/mes**, calculado como referencia para un estudiante universitario que vive en piso compartido en València (zona universitaria / Benimaclet):

- **Alquiler de habitación en piso compartido (420 €/mes):** estimación media de oferta en barrios universitarios de València (Benimaclet, Algirós, Blasco Ibáñez) según portales inmobiliarios y datos municipales de vivienda.
- **Alimentación básica en hogar (180 €/mes):** cesta mensual individual ajustada por la evolución del grupo *Alimentos y bebidas no alcohólicas* del IPC (INE).
- **Suministros compartidos (75 €/mes):** parte proporcional por estudiante de electricidad (referencia tarifas REE), agua, gas e internet fibra en un piso de 3-4 habitaciones.
- **Transporte urbano en València (40 €/mes):** abono mensual joven / títulos multiviaje de EMT València y Metrovalencia.

*(Total base = 420 + 180 + 75 + 40 = 715 €).*

#### `GET /ipc/grupos`
Devuelve las combinaciones `(grupo, provincia)` disponibles en la base de datos. Por defecto `GET /ipc` usa `grupo="Índice general"` y `provincia="Valencia"`.

```json
{
  "series": [
    { "grupo": "Alimentos y bebidas no alcohólicas", "provincia": "Valencia" },
    { "grupo": "Índice general", "provincia": "Valencia" }
  ]
}
```
