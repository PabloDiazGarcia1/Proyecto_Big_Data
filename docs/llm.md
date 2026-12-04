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