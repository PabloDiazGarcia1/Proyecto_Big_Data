# Plan de limpieza de datos del INE - BolsilloUni

Autor: Javier Garrido López
Fecha: 09/12/2026

## 1. Objetivo

El objetivo es analizar la estructura de los datos del IPC
proporcionados por el Instituto Nacional de Estadística (INE)
y diseñar un proceso de limpieza mediante Apache Spark.

Estos datos permitirán conocer la evolución de los precios
y del coste de vida de los estudiantes universitarios.

## 2. Estructura de los datos del INE

La API del INE puede devolver información en formato JSON.

Los principales campos esperados son:

- COD: identificador de la serie.
- Nombre: descripción de la serie.
- MetaData: información adicional de la serie.
- Data: conjunto de observaciones.
- Fecha: fecha del registro.
- Anyo: año del registro.
- FK_Periodo: identificador del periodo.
- Valor: valor del indicador.

Esta estructura deberá confirmarse con la respuesta real
de la API obtenida por el responsable de ingesta.

## 3. Estructura de los datos limpios

| Campo | Tipo | Descripción |
|---|---|---|
| fecha | DATE | Fecha mensual del registro |
| grupo | TEXT | Categoría de gasto |
| provincia | TEXT | Provincia correspondiente |
| valor | NUMERIC | Índice del IPC |

## 4. Plan de limpieza con PySpark

### 4.1. Valores nulos

- Identificar los valores nulos.
- Descartar registros sin campos obligatorios.
- No sustituir valores desconocidos por cero.
- Registrar el número de registros descartados.

### 4.2. Formato de fechas

- Convertir las fechas al formato AAAA-MM-DD.
- Utilizar el primer día de cada mes.
- Detectar fechas incorrectas.
- Adaptar las fechas originales del JSON al formato final.

### 4.3. Formato numérico

- Convertir los valores del IPC a tipo numérico.
- Sustituir las comas decimales por puntos.
- Detectar valores no numéricos o incorrectos.

### 4.4. Unidades de medida

- Diferenciar los índices del IPC de las tasas porcentuales.
- Comprobar la base de referencia de cada índice.
- No mezclar series con diferentes bases.
- No interpretar los índices como cantidades en euros.

### 4.5. Duplicados

- Detectar y eliminar registros exactamente iguales.
- Utilizar fecha, grupo y provincia como clave.
- Separar registros con valores contradictorios.

### 4.6. Normalización de textos

- Eliminar espacios innecesarios.
- Unificar los nombres de las provincias.
- Normalizar las categorías de gasto.

## 5. Transformaciones posteriores

Una vez realizada la limpieza, se calcularán:

- Variación mensual del IPC.
- Variación interanual del IPC.
- Media móvil de 3 meses.
- Media móvil de 12 meses.

Variación mensual:

(IPC actual / IPC del mes anterior - 1) * 100

Variación interanual:

(IPC actual / IPC del mismo mes del año anterior - 1) * 100

Si no existen datos del periodo necesario, el resultado
será nulo.

## 6. Integración con PostgreSQL

Spark leerá los datos originales de la tabla raw_ipc.

Los datos limpios se almacenarán en la tabla ipc.

Las variaciones y medias móviles se almacenarán en
la tabla ipc_variacion.

## 7. Control de calidad

Se comprobará:

- Ausencia de valores nulos en campos obligatorios.
- Ausencia de registros duplicados.
- Formatos de fecha correctos.
- Valores numéricos válidos.
- Coherencia de las unidades de medida.
- Compatibilidad con el esquema de PostgreSQL.

## 8. Próximos pasos

- Confirmar la estructura real del JSON del INE.
- Validar el proceso de limpieza con datos reales.
- Implementar las variaciones y medias móviles.
- Integrar Spark con PostgreSQL y Docker.

## 9. Conclusión

El proceso de limpieza permitirá transformar los datos
originales del INE en información estructurada y fiable,
facilitando su utilización desde la API y las
visualizaciones de BolsilloUni.

## Resultados de la implementación (10/12/2026)

Se ha implementado y comprobado el proceso de lectura, transformación, limpieza y almacenamiento de datos mediante PySpark y PostgreSQL.

### Archivos desarrollados

- `lectura_bd.py`: conexión y lectura de las tablas de PostgreSQL mediante JDBC.
- `transformacion_datos.py`: transformación de los datos originales del INE y REE.
- `limpieza_ipc.py`: normalización, validación y eliminación de duplicados.
- `guardado_bd.py`: almacenamiento de los datos procesados en PostgreSQL.
- `variaciones_ipc.py`: cálculo de variaciones mensuales, interanuales y medias móviles de tres meses.

### Resultados obtenidos

| Indicador | Registros |
|---|---:|
| IPC antes de la limpieza | 8162 |
| IPC después de la limpieza | 8162 |
| Precios de electricidad | 24 |
| Registros de IPC procesados | 8162 |
| Variaciones mensuales disponibles | 7420 |
| Medias móviles disponibles | 6678 |
| Variaciones interanuales disponibles | 0 |

Las variaciones interanuales no están disponibles debido a que todavía no existe suficiente histórico de datos para comparar cada mes con el mismo mes del año anterior.

Se ha verificado mediante consultas SQL que los datos se han almacenado correctamente en PostgreSQL.

**Autor:** Javier Garrido López.


## Integración de Spark en Docker (11/12/2026)

Se ha integrado el procesamiento de datos con PySpark dentro de Docker,
permitiendo ejecutar el proceso sin depender de una instalación local
de Java, Spark o Hadoop en el ordenador del usuario.

### Cambios realizados

- Creación del Dockerfile de Spark.
- Incorporación del servicio Spark en docker-compose.yml.
- Adaptación de la conexión a PostgreSQL mediante variables de entorno.
- Configuración automática del conector JDBC de PostgreSQL.
- Ejecución del proceso de transformación, limpieza y cálculo de variaciones.
- Comunicación entre Spark y PostgreSQL mediante la red de Docker.

### Comandos de ejecución

Construcción de la imagen de Spark:

```bash
docker compose build spark
```

Prueba de conexión y lectura de PostgreSQL:

```bash
docker compose run --rm spark python spark/lectura_bd.py
```

Ejecución del procesamiento completo:

```bash
docker compose run --rm spark
```

### Resultados de la verificación

| Tabla | Registros |
|---|---:|
| ipc | 8162 |
| precio_luz | 24 |
| ipc_variacion | 8162 |
| Total | 16348 |

Se ha comprobado mediante consultas SQL que el procesamiento desde
Docker mantiene el número de registros esperado.

Las variaciones interanuales siguen pendientes de disponer de
suficiente histórico de datos.

La integración permite ejecutar el procesamiento de BolsilloUni
en un entorno Docker, facilitando su portabilidad y reproducibilidad.

Autor: Javier Garrido López.
