# Elección del LLM y Tool Calling

## Modelo seleccionado

Gemini 3.1 Flash-Lite.

Se ha elegido este modelo porque es ligero, rápido y compatible con tool calling. No requiere instalar modelos localmente ni disponer de una GPU.

## Librería seleccionada

`google-genai`, librería oficial de Google para Python.

Permite conectar con Gemini y ejecutar funciones externas mediante tool calling sin necesidad de utilizar frameworks adicionales como LangChain.

## Aplicación en BolsilloUni

El modelo interpretará las preguntas del usuario y seleccionará las herramientas necesarias para consultar los endpoints de nuestra API, evitando el acceso directo a la base de datos.