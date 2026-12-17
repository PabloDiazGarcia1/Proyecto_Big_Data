# Memoria de uso de la IA

## Herramientas usadas

- ChatGPT: asistencia durante el desarrollo y la depuración.
- Gemini: modelo de lenguaje integrado en BolsilloUni.

## Para qué las usamos

### Pablo Prost

- Configuración del entorno de desarrollo con Docker.
- Diagnóstico de problemas de PostgreSQL, ingesta y Spark.
- Adaptación de las herramientas del IPC a datos reales.
- Incorporación de una herramienta de consulta de series.
- Mejora del prompt del asistente.
- Preparación de pruebas y documentación técnica.

## Qué nos dieron y qué aceptamos

ChatGPT propuso modificaciones del código, comandos
para comprobar los servicios y mejoras del prompt.

Se aceptaron las modificaciones después de revisar
el código y realizar pruebas directas de las herramientas.

## Qué corregimos o descartamos

- Se eliminó el bloque de datos simulados del IPC.
- Se corrigió el nombre de la provincia a Valencia,
  tras consultar los datos disponibles.
- Se evitó considerar exitosas las pruebas del chat,
  ya que devolvieron HTTP 502.

## Qué aprendimos

- Configuración de servicios mediante Docker Compose.
- Gestión segura de variables de entorno.
- Diferencia entre datos simulados y datos reales.
- Uso de herramientas mediante function calling.
- Validación de resultados contra una base de datos.
- Realización de commits separados por funcionalidad.

## Evidencias

Las capturas se almacenarán en docs/capturas_ia/.