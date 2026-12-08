# Prueba de APIs externas - BolsilloUni

**Responsable:** Eduardo Caicedo (en remoto).

## INE

- Petición GET: https://servicios.ine.es/wstempus/js/ES/DATOS_TABLA/76141?date=20260101:20261207
- Consulta UTC: 2026-12-08T16:05:02.949058+00:00
- Estado HTTP: 200.
- Series del IPC de Valencia: 56.
- IPC general de 2026-10: 105.587 (índice, no porcentaje).
- Respuesta JSON: lista de series con Nombre, COD y Data.

## REE

- Petición GET: https://apidatos.ree.es/es/datos/mercados/precios-mercados-tiempo-real?start_date=2026-12-07T00:00&end_date=2026-12-07T23:59&time_trunc=hour
- Consulta UTC: 2026-12-08T16:05:03.400899+00:00
- Estado HTTP: 200.
- Registros horarios PVPC: 24.
- Primer precio: 202.14 EUR/MWh a las 00:00 del 7 de diciembre de 2026.
- Respuesta JSON: included contiene las series; se selecciona PVPC y no el precio spot.

## Cómo probarlo

Desde la raíz del proyecto:

```bash
python3 ingesta/prueba_apis.py
```

Las dos peticiones devuelven datos reales sin claves. Las muestras se guardan en ingesta/muestras.
El INE se filtra por Valencia y REE se guarda completo. Las fechas están fijadas para reproducir la prueba.
Si falla una API, se prueba igualmente la otra.

Documentación oficial:
- INE: https://www.ine.es/dyngs/DAB/index.htm?cid=1100
- REData: https://www.ree.es/es/datos/apidatos

Esta tarea comprueba la conexión; todavía no carga datos en PostgreSQL.
