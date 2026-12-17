# Elección del LLM y Tool Calling

## Modelo seleccionado

Gemini 3.1 Flash-Lite.

Se ha elegido este modelo porque es ligero, rápido y compatible con tool calling. No requiere instalar modelos localmente ni disponer de una GPU.

## Librería seleccionada

`google-genai`, librería oficial de Google para Python.

Permite conectar con Gemini y ejecutar funciones externas mediante tool calling sin necesidad de utilizar frameworks adicionales como LangChain.

## Aplicación en BolsilloUni

El modelo interpretará las preguntas del usuario y seleccionará las herramientas necesarias para consultar los endpoints de nuestra API, evitando el acceso directo a la base de datos.

## Primera prueba de Tool Calling

Se ha implementado la herramienta `consultar_ipc`, que recibe como parámetros el grupo de gasto y la provincia.

Para esta primera prueba se utilizan datos simulados, siguiendo el formato establecido en el documento técnico del proyecto.

### Pregunta de prueba

¿Cuánto ha subido el IPC de alimentación en Valencia?

### Resultado esperado

El modelo debe seleccionar la herramienta `consultar_ipc` y generar una respuesta indicando una variación interanual del 3,3 %, correspondiente a octubre de 2026, aclarando que son datos simulados.

### Ejecución

`python -m api.llm.test_tool_calling`

### Próximos pasos

- Sustituir los datos simulados por llamadas a los endpoints de FastAPI.
- Implementar las herramientas de electricidad y presupuesto.
- Integrar el LLM con el endpoint `/chat`.


## Conexión del LLM a la API — 09/12/2026

### Objetivo

Conectar las herramientas del LLM con los endpoints de FastAPI mediante peticiones HTTP, siguiendo el contrato de endpoints de BolsilloUni.

### Herramientas implementadas

| Herramienta | Método | Endpoint |
|---|---|---|
| `consultar_ipc` | GET | `/ipc` |
| `consultar_luz_hoy` | GET | `/luz/hoy` |
| `mejor_hora_luz` | GET | `/luz/mejor-hora` |
| `simular_presupuesto` | POST | `/presupuesto` |

### Variables de entorno

- `GEMINI_API_KEY`: clave de acceso a Gemini.
- `GEMINI_MODEL`: modelo utilizado.
- `API_BASE_URL`: dirección de la API.
- `USE_MOCK_DATA`: activa o desactiva los datos simulados.
- `USE_MOCK_PRESUPUESTO`: permite simular el presupuesto de forma independiente.

### Control de errores

Las peticiones HTTP utilizan un timeout de 10 segundos y control de excepciones.

Cuando la API no está disponible, las herramientas devuelven un mensaje de error. El LLM informa al usuario de que no hay datos disponibles sin inventar cifras.

En modo real no se utilizan automáticamente los datos simulados si falla la API.

### Resultados de las pruebas obligatorias

| Prueba | Resultado obtenido | Estado |
|---|---|---|
| Pregunta con datos disponibles | Gemini consultó el IPC y devolvió las variaciones mensuales de septiembre y octubre de 2026, indicando que eran datos simulados. | Correcto |
| API no disponible | Gemini informó de que no había datos disponibles sobre el precio de la luz, sin inventar cifras. | Correcto |
| Pregunta ambigua | Ante «¿Cuánto cuesta?», Gemini solicitó una aclaración y explicó las consultas disponibles. | Correcto |
| Pregunta fuera de tema | Ante una pregunta sobre la capital de Francia, Gemini explicó que solo responde sobre precios, electricidad, IPC y gastos de estudiantes. | Correcto |

### Pruebas adicionales de las herramientas

| Herramienta | Resultado simulado | Estado |
|---|---|---|
| `consultar_ipc` | Variación mensual del 0,4 % en septiembre y del 0,5 % en octubre de 2026. | Correcto |
| `consultar_luz_hoy` | Precio medio de 68,4 €/MWh del 04/12/2026. | Correcto |
| `mejor_hora_luz` | Franja de 03:00 a 05:00, precio medio de 41,2 €/MWh y ahorro del 38,5 %. | Correcto |
| `simular_presupuesto` | Ingresos de 900 €, gasto total estimado de 835 € y saldo estimado de 65 €. | Correcto |

### Prueba conversacional del presupuesto

Usuario: Tengo 900 euros al mes, ¿me llega?

El asistente solicitó el barrio y los gastos adicionales mensuales.

Usuario: Vivo en Benimaclet y tengo 120 euros de gastos adicionales al mes.

Gemini ejecutó `simular_presupuesto(900, 120, "Benimaclet")` y devolvió un saldo estimado de 65 €, indicando la fecha de los datos simulados y mostrando el aviso correspondiente.

### Ejecución

Desde la raíz del proyecto y con el entorno virtual activado:

`python -m api.llm.test_tool_calling`

### Estado de la integración

- Herramientas HTTP implementadas.
- Cuatro herramientas registradas en Gemini.
- Pruebas individuales con datos simulados superadas.
- Pruebas de tool calling superadas.
- Cuatro pruebas obligatorias superadas.
- Prueba conversacional de presupuesto superada.
- Validación de la comunicación HTTP con FastAPI: correcta.
- Validación con datos reales de PostgreSQL: pendiente.

### Git

- Autor: Pablo Prost.
- Rama: `feat/llm-api-real`.
- Revisor asignado para la futura PR: Pablo Díaz.

## Validación de la integración HTTP con FastAPI

### Integración

Se ha actualizado la rama `feat/llm-api-real` con los cambios de `feat/develop` para disponer de la implementación de FastAPI.

Las cuatro herramientas del LLM realizan peticiones HTTP utilizando `requests` y la variable de entorno `API_BASE_URL`.

### Configuración del entorno

- `API_BASE_URL=http://localhost:8000`
- `USE_MOCK_DATA=false`
- `USE_MOCK_PRESUPUESTO=false`

La variable `API_DATOS_SIMULADOS` permite identificar los datos de prueba recibidos desde FastAPI, aunque la comunicación HTTP sea real.

### Arranque del servidor

`python -m uvicorn api.main:app --reload --port 8000`

### Resultados de las pruebas HTTP

| Método | Endpoint | Resultado | Estado |
|---|---|---|---|
| GET | `/health` | Estado ok | Correcto |
| GET | `/ipc` | Serie histórica de septiembre y octubre de 2026 | Correcto |
| GET | `/luz/hoy` | Precio medio de 68,4 €/MWh del 09/12/2026 | Correcto |
| GET | `/luz/mejor-hora?horas=2` | Franja de 03:00 a 05:00 | Correcto |
| POST | `/presupuesto` | Saldo estimado de 65 € | Correcto |

### Observaciones

La comunicación HTTP con FastAPI funciona correctamente. Sin embargo, la implementación actual de los endpoints devuelve datos de prueba definidos en el código de la API.

La validación de los datos procedentes de PostgreSQL queda pendiente de la integración correspondiente.

### Estado final

- Conexión HTTP con FastAPI: validada.
- Cuatro herramientas implementadas y registradas en Gemini.
- Pruebas obligatorias con datos


## Pruebas con datos reales

Fecha: 16/12/2026
Responsable: Pablo Prost.

Se ha desactivado el modo simulado y se han realizado
pruebas directas de las herramientas contra FastAPI
y PostgreSQL con datos procedentes del INE y REE.

| Herramienta | Resultado | Estado |
|---|---|---|
| consultar_grupos_ipc | 14 grupos disponibles para Valencia | Correcto |
| consultar_ipc | Índice general de noviembre: 105,21 | Correcto |
| consultar_luz_hoy | Precio medio: 241,86 €/MWh | Correcto |
| mejor_hora_luz | 05:00-06:00, 176,28 €/MWh | Correcto |

La provincia debe consultarse como Valencia.

La variación interanual del IPC aparece como null
en los registros consultados. No debe inventarse.

### Pruebas de integración /chat

| Prueba | Resultado | Estado |
|---|---|---|
| Pregunta con datos reales | HTTP 502 | Pendiente |
| Pregunta ambigua | HTTP 502 | Pendiente |
| Pregunta fuera de tema | HTTP 502 | Pendiente |
| Base de datos apagada | No realizada | Pendiente |

Las herramientas funcionan de manera independiente.
Las pruebas de integración quedan pendientes de
validación del acceso al LLM.