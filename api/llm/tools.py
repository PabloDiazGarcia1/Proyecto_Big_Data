
import os
import requests

from datetime import date
from dotenv import load_dotenv

load_dotenv()

API_BASE_URL = os.getenv(
    "API_BASE_URL", "http://localhost:8000"
).rstrip("/")

USE_MOCK_DATA = (
    os.getenv("USE_MOCK_DATA", "false").lower() == "true"
)

USE_MOCK_PRESUPUESTO = (
    os.getenv("USE_MOCK_PRESUPUESTO", "false").lower() == "true"
)

API_DATOS_SIMULADOS = (
    os.getenv("API_DATOS_SIMULADOS", "true").lower() == "true"
)

def llamar_api(endpoint, params=None, datos=None):
    """Realiza peticiones HTTP a la API de BolsilloUni."""

    try:
        url = f"{API_BASE_URL}{endpoint}"

        if datos is None:
            r = requests.get(url, params=params, timeout=10)
        else:
            r = requests.post(url, json=datos, timeout=10)

        r.raise_for_status()

        resultado = r.json()

        if not resultado or not isinstance(resultado, dict):
            return {"error": "No hay datos disponibles"}

        if API_DATOS_SIMULADOS and "error" not in resultado:
            resultado["simulado"] = True

        return resultado

    except (requests.RequestException, ValueError):
        return {
            "error": "No hay datos disponibles ahora mismo"
        }


def consultar_ipc(
    grupo: str,
    provincia: str,
    desde: str,
    hasta: str
) -> dict:
    """
    Consulta la serie histórica del IPC y sus variaciones.

    Args:
        grupo: Grupo de gasto, por ejemplo Alimentos.
        provincia: Provincia que se quiere consultar.
        desde: Fecha inicial en formato AAAA-MM-DD.
        hasta: Fecha final en formato AAAA-MM-DD.
    """

    print(f"[TOOL CALL] consultar_ipc({grupo}, {provincia}, {desde}, {hasta})")

    if USE_MOCK_DATA:
        if (
            grupo.lower() != "alimentos"
            or provincia.lower() != "valencia"
        ):
            return {"error": "No hay datos disponibles"}

        serie = [
            {
                "fecha": "2026-09-01",
                "valor": 118.4,
                "var_mensual": 0.4,
                "var_interanual": 3.1,
                "media_movil_3m": 3.0
            },
            {
                "fecha": "2026-10-01",
                "valor": 119.0,
                "var_mensual": 0.5,
                "var_interanual": 3.3,
                "media_movil_3m": 3.2
            }
        ]

        serie = [
            dato for dato in serie
            if desde <= dato["fecha"] <= hasta
        ]

        if not serie:
            return {"error": "No hay datos para esas fechas"}

        return {
            "simulado": True,
            "grupo": grupo,
            "provincia": provincia,
            "serie": serie
        }

    return llamar_api(
        "/ipc",
        params={
            "grupo": grupo,
            "provincia": provincia,
            "desde": desde,
            "hasta": hasta
        }
    )


def consultar_luz_hoy() -> dict:
    """
    Consulta el precio horario de la electricidad de hoy.
    Los precios se expresan en euros por MWh.
    """

    print("[TOOL CALL] consultar_luz_hoy()")

    if USE_MOCK_DATA:
        return {
            "simulado": True,
            "fecha": "2026-12-04",
            "precio_medio_mwh": 68.4,
            "horas": [
                {
                    "fecha_hora": "2026-12-04T00:00:00",
                    "precio_mwh": 52.1
                },
                {
                    "fecha_hora": "2026-12-04T01:00:00",
                    "precio_mwh": 45.8
                }
            ]
        }

    return llamar_api("/luz/hoy")


def mejor_hora_luz(horas: int = 1) -> dict:
    """
    Consulta la franja horaria seguida más barata.

    Args:
        horas: Número de horas consecutivas.
    """

    print(f"[TOOL CALL] mejor_hora_luz({horas})")

    if horas < 1 or horas > 12:
        return {"error": "El número de horas debe estar entre 1 y 12"}

    if USE_MOCK_DATA:
        if horas == 1:
            return {
                "simulado": True,
                "fecha": "2026-12-04",
                "franja_mas_barata": {
                    "inicio": "03:00",
                    "fin": "04:00"
                },
                "precio_medio_mwh": 39.0,
                "ahorro_vs_media_pct": 43.0
            }

        if horas == 2:
            return {
                "simulado": True,
                "fecha": "2026-12-04",
                "franja_mas_barata": {
                    "inicio": "03:00",
                    "fin": "05:00"
                },
                "precio_medio_mwh": 41.2,
                "ahorro_vs_media_pct": 38.5
            }

        return {"error": "No hay datos simulados para esa duración"}

    return llamar_api(
        "/luz/mejor-hora",
        params={"horas": horas}
    )


def simular_presupuesto(
    ingresos: float,
    gastos: float,
    barrio: str
) -> dict:
    """
    Estima el presupuesto mensual de un estudiante.

    Args:
        ingresos: Ingresos mensuales en euros.
        gastos: Gastos adicionales mensuales en euros.
        barrio: Barrio donde vive el estudiante.
    """

    print(f"[TOOL CALL] simular_presupuesto({ingresos}, {gastos}, {barrio})")

    if ingresos < 0 or gastos < 0:
        return {"error": "Los importes no pueden ser negativos"}

    if USE_MOCK_DATA or USE_MOCK_PRESUPUESTO:
        if barrio.lower().strip() != "benimaclet":
            return {"error": "No hay datos simulados para ese barrio"}

        gasto_base = 715.0
        gasto_total = round(gasto_base + gastos, 2)
        saldo = round(ingresos - gasto_total, 2)

        avisos = []

        if gasto_total > ingresos * 0.9:
            avisos.append(
                "El gasto estimado supera el 90 % "
                "de tus ingresos mensuales."
            )

        return {
            "simulado": True,
            "fecha_datos": "2026-11-01",
            "barrio": barrio,
            "ingresos": ingresos,
            "gasto_total_estimado": gasto_total,
            "saldo_estimado": saldo,
            "avisos": avisos
        }

    return llamar_api(
        "/presupuesto",
        datos={
            "ingresos": ingresos,
            "gastos": gastos,
            "barrio": barrio
        }
    )
