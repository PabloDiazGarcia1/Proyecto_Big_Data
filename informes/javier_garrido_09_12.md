# Informe de contribución individual

## 1. Datos generales

- Proyecto: BolsilloUni
- Alumno: Javier Garrido López
- Fecha: 09/12/2026
- Modalidad: Remoto
- Rama: feat/spark-limpieza

## 2. Trabajo realizado

Durante esta sesión se ha trabajado en la revisión
de los requisitos y de la estructura prevista de los
datos del IPC proporcionados por el INE.

Se ha diseñado un plan de limpieza mediante Apache
Spark para preparar los datos antes de almacenarlos
en PostgreSQL.

Las tareas realizadas han sido:

- Identificación de los campos esperados del INE.
- Definición del tratamiento de valores nulos.
- Normalización de formatos de fechas.
- Conversión de valores a formato numérico.
- Identificación de las unidades de medida.
- Tratamiento de registros duplicados.
- Normalización de nombres de provincias.
- Desarrollo de un prototipo de limpieza con PySpark.
- Definición de la estructura final de los datos.

## 3. Archivos desarrollados

- docs/plan_limpieza_ine.md
- spark/limpieza_ipc.py

## 4. Resultados

Se ha preparado un plan de limpieza y una función
inicial de PySpark para transformar los datos del IPC
en información estructurada y compatible con el
esquema propuesto de PostgreSQL.

## 5. Próximos pasos

- Confirmar la estructura real de los datos del INE.
- Validar el código con datos reales.
- Calcular las variaciones mensuales e interanuales.
- Calcular las medias móviles de 3 y 12 meses.
- Integrar Spark con PostgreSQL y Docker.

## 6. Estado de la tarea

Plan de limpieza y prototipo inicial desarrollados.

Pendiente de validación con los datos reales del INE
y de ejecución del código en Spark.
