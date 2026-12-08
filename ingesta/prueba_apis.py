import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen

# Carpeta donde se guardan las respuestas reales
carpeta = Path(__file__).parent / "muestras"
carpeta.mkdir(exist_ok=True)

# URLs de las dos APIs públicas
url_ine = "https://servicios.ine.es/wstempus/js/ES/DATOS_TABLA/76141?date=20260101:20261207"
url_ree = (
    "https://apidatos.ree.es/es/datos/mercados/precios-mercados-tiempo-real"
    "?start_date=2026-12-07T00:00&end_date=2026-12-07T23:59&time_trunc=hour"
)


def guardar(nombre, url, estado, datos):
    muestra = {
        "consultado_utc": datetime.now(timezone.utc).isoformat(),
        "url": url,
        "http_status": estado,
        "datos": datos
    }
    with open(carpeta / nombre, "w", encoding="utf-8") as archivo:
        json.dump(muestra, archivo, ensure_ascii=False, indent=2)
        archivo.write("\n")


errores = 0

# Prueba del INE: IPC de Valencia
try:
    with urlopen(url_ine, timeout=30) as respuesta:
        estado = respuesta.status
        datos = json.load(respuesta)

    series = []
    for serie in datos:
        if serie["Nombre"].startswith("Valencia/València.") and serie["Data"]:
            series.append(serie)

    if not series:
        raise ValueError("No hay datos del IPC de Valencia")

    print("INE:", estado, "- Series de Valencia:", len(series))
    for serie in series:
        if serie["COD"] == "IPC308208":
            print("IPC general:", serie["Data"][0]["Valor"])

    guardar("prueba_ine.json", url_ine, estado, series)

except Exception as error:
    print("Error INE:", error)
    errores += 1

# Prueba de REE: precio horario PVPC
try:
    with urlopen(url_ree, timeout=30) as respuesta:
        estado = respuesta.status
        datos = json.load(respuesta)

    precios = []
    for serie in datos["included"]:
        if serie["type"] == "PVPC":
            precios = serie["attributes"]["values"]

    if not precios:
        raise ValueError("No hay precios PVPC")

    print("REE:", estado, "- Registros PVPC:", len(precios))
    print("Primer precio:", precios[0]["value"], "EUR/MWh")

    guardar("prueba_ree.json", url_ree, estado, datos)

except Exception as error:
    print("Error REE:", error)
    errores += 1

if errores:
    raise SystemExit(1)
