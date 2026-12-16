# Spark: procesamiento periódico y visualización del IPC

## Ejecución

El contenedor Spark realiza la transformación de las tablas crudas y calcula las variaciones del IPC. Si ambos scripts terminan correctamente, espera 3600 segundos antes de repetir el ciclo; si alguno devuelve un código distinto de cero, espera 60 segundos.

```bash
docker compose up -d --build
docker compose logs -f spark
```

Spark no debe terminar tras una ejecución correcta. Si la ingesta aún no ha guardado datos o si no se obtienen observaciones válidas, muestra un mensaje explicativo y devuelve un código de error, sin escribir las tablas finales.

## Prueba de arranque desde una base vacía (16/12/2026)

Se construyeron las imágenes y se utilizaron un proyecto Compose aislado y un volumen nuevo (sin borrar la base de desarrollo). El archivo de Compose original no se modificó: durante la prueba se desactivaron temporalmente los puertos publicados para evitar conflictos con el proyecto principal.

1. PostgreSQL arrancó con las cinco tablas a cero.
2. Se inició Spark antes de la ingesta. Los logs confirmaron el mensaje de tablas crudas vacías y el reintento a los 60 segundos.
3. Se inició la ingesta normal de INE y REE. Ambos servicios guardaron una respuesta real.
4. Spark reintentó sin intervención manual, guardó las tres tablas y pasó al intervalo de 3600 segundos.
5. Se comprobaron los demás servicios: la API `/docs`, `/luz/hoy` y el frontend devolvieron HTTP 200.

### Recuentos tras el primer procesamiento automático

| Tabla | Filas |
|---|---:|
| raw_ipc | 1 |
| raw_precio_luz | 1 |
| ipc | 8904 |
| precio_luz | 24 |
| ipc_variacion | 8904 |

Se verificaron cero claves duplicadas y cero variaciones sin su registro correspondiente del IPC. Las variaciones interanuales no estaban disponibles con el intervalo inicial de diciembre de 2025 a noviembre de 2026.

## Consultas de comprobación

`spark/comprobar_bd.sql` comprueba los recuentos, las claves duplicadas, la cobertura de indicadores y la integridad de las variaciones. Desde PowerShell, con PostgreSQL levantado:

```powershell
Get-Content -Raw -Encoding UTF8 spark/comprobar_bd.sql | docker compose exec -T postgres psql -U bolsillouni -d bolsillouni -v ON_ERROR_STOP=1
```

## Visualización

El script `graficos.py` filtra y ordena los datos de `ipc_variacion` con Spark y convierte únicamente la serie seleccionada a Pandas para graficar. Por defecto utiliza el grupo **Índice general** y la provincia **Valencia**, valores reales de PostgreSQL. Prioriza la variación interanual y, si falta el histórico para calcularla, representa la mensual con un título y una nota que lo indican.

En Windows se verificó un error de inicialización de Hadoop con la descarga automática del driver; por ello se utiliza el contenedor Linux, evitando depender de una configuración de Spark específica de cada ordenador.

```powershell
docker compose build spark
docker compose run --rm --no-deps -v "${PWD}/docs/img:/app/docs/img" spark python spark/graficos.py
```

Se guarda en `docs/img/ipc_evolucion.png`. El script también admite `--grupo` y `--provincia` para seleccionar otra serie; para graficar se necesitan observaciones disponibles en la tabla de variaciones.

## Histórico para el gráfico interanual

Para conseguir comparaciones interanuales reales, en la base aislada se pidió a la **misma tabla del INE (76141)** el intervalo 01/01/2024–16/12/2026, sin cambiar el código de ingesta ni introducir datos sintéticos. Se guardó la respuesta original mediante la función `guardar_raw` de la ingesta.

La carga de histórico se puede reproducir en un entorno de prueba con la ingesta levantada:

```powershell
docker compose exec -T ingesta python -c "import requests; from ingesta import guardar_raw; r=requests.get('https://servicios.ine.es/wstempus/js/ES/DATOS_TABLA/76141',params={'date':'20240101:20261216'},timeout=90); r.raise_for_status(); d=r.json(); assert isinstance(d,list) and d; guardar_raw('raw_ipc',d)"
docker compose run --rm --no-deps spark sh -c 'python spark/transformacion_datos.py && python spark/variaciones_ipc.py'
docker compose run --rm --no-deps -v "${PWD}/docs/img:/app/docs/img" spark python spark/graficos.py
```

Resultados de la prueba con el histórico ampliado: 25.970 filas en `ipc`, 24 en `precio_luz` y 25.970 en `ipc_variacion`. Se obtuvieron 25.228 variaciones mensuales, 17.066 interanuales y 24.486 medias móviles. Se comprobó que las claves duplicadas y las variaciones sin IPC eran cero.

El gráfico utiliza las 23 variaciones interanuales disponibles de Valencia, desde enero de 2025 hasta noviembre de 2026. La imagen se incluye en el repositorio:

![Evolución interanual del IPC de Valencia](../docs/img/ipc_evolucion.png)

Se repitieron ambos scripts contra las mismas dos respuestas del INE y la misma respuesta de REE: los recuentos se mantuvieron en 25.970, 24 y 25.970, con cero claves duplicadas y cero variaciones sin IPC. El volumen de prueba se puede eliminar sin afectar la base de desarrollo.
