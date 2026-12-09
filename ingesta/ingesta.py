import os
import sys
import time
from datetime import date

import requests
import psycopg2
from psycopg2.extras import Json


def conectar():
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=os.getenv("POSTGRES_PORT", "5432"),
        dbname=os.getenv("POSTGRES_DB", "bolsillouni"),
        user=os.getenv("POSTGRES_USER", "bolsillouni"),
        password=os.getenv("POSTGRES_PASSWORD")
    )


def guardar_raw(tabla, datos):
    conn = conectar()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    f"INSERT INTO {tabla} (payload) VALUES (%s)",
                    (Json(datos),)
                )
    finally:
        conn.close()


def ingesta_ree():
    hoy = date.today().isoformat()
    url = "https://apidatos.ree.es/es/datos/mercados/precios-mercados-tiempo-real"
    parametros = {
        "start_date": hoy + "T00:00",
        "end_date": hoy + "T23:59",
        "time_trunc": "hour"
    }

    respuesta = requests.get(url, params=parametros, timeout=30)
    respuesta.raise_for_status()
    guardar_raw("raw_precio_luz", respuesta.json())
    print("REE: datos guardados")


def ingesta_ine():
    hoy = date.today()
    inicio = date(hoy.year - 1, hoy.month, 1)
    url = "https://servicios.ine.es/wstempus/js/ES/DATOS_TABLA/76141"
    parametros = {"date": f"{inicio:%Y%m%d}:{hoy:%Y%m%d}"}

    respuesta = requests.get(url, params=parametros, timeout=30)
    respuesta.raise_for_status()
    guardar_raw("raw_ipc", respuesta.json())
    print("INE: datos guardados")


if __name__ == "__main__":
    ingesta_ree()
    ingesta_ine()

    # En modo programado, REE cada hora e INE al cambiar de mes.
    if "--programado" in sys.argv:
        ultimo_mes = date.today().strftime("%Y-%m")

        while True:
            time.sleep(3600)

            try:
                ingesta_ree()
            except (requests.RequestException, psycopg2.Error) as error:
                print("Error REE:", error)

            mes_actual = date.today().strftime("%Y-%m")
            if mes_actual != ultimo_mes:
                try:
                    ingesta_ine()
                    ultimo_mes = mes_actual
                except (requests.RequestException, psycopg2.Error) as error:
                    print("Error INE:", error)
