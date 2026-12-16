import os
from datetime import timedelta
from typing import Optional
from zoneinfo import ZoneInfo

import psycopg2
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from psycopg2.extras import RealDictCursor
from pydantic import BaseModel

if __package__:
    from .llm.chat import responder
else:
    from llm.chat import responder

load_dotenv()

ZONA_MADRID = ZoneInfo("Europe/Madrid")

app = FastAPI(title="BolsilloUni API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class PresupuestoRequest(BaseModel):
    ingresos: float
    gastos: float = 0.0
    barrio: str = "Benimaclet"


class ChatRequest(BaseModel):
    mensaje: str


def consultar(sql: str, parametros: tuple = ()):
    try:
        conn = psycopg2.connect(
            host=os.getenv("POSTGRES_HOST", "localhost"),
            port=os.getenv("POSTGRES_PORT", "5432"),
            dbname=os.getenv("POSTGRES_DB", "bolsillouni"),
            user=os.getenv("POSTGRES_USER", "bolsillouni"),
            password=os.getenv("POSTGRES_PASSWORD"),
        )
    except psycopg2.Error as exc:
        raise HTTPException(
            status_code=503,
            detail=f"No se pudo conectar con PostgreSQL: {exc}",
        )
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(sql, parametros)
            return cur.fetchall()
    finally:
        conn.close()


def obtener_precios_luz_hoy():
    filas = consultar(
        """
        SELECT fecha_hora, precio_mwh
        FROM precio_luz
        WHERE (fecha_hora AT TIME ZONE 'Europe/Madrid')::date = (now() AT TIME ZONE 'Europe/Madrid')::date
        ORDER BY fecha_hora
        """
    )
    if not filas:
        raise HTTPException(
            status_code=404,
            detail="No hay datos de precio de la luz disponibles para hoy.",
        )
    return filas


def mejor_franja(precios: list[float], horas: int):
    medias = [
        sum(precios[i : i + horas]) / horas
        for i in range(len(precios) - horas + 1)
    ]
    i = medias.index(min(medias))
    return i, medias[i]


@app.get("/health")
def health():
    return {"estado": "ok"}


@app.get("/luz/hoy")
def luz_hoy():
    filas = obtener_precios_luz_hoy()
    horas = []
    for fila in filas:
        dt_madrid = fila["fecha_hora"].astimezone(ZONA_MADRID)
        horas.append(
            {
                "fecha_hora": dt_madrid.isoformat(),
                "precio_mwh": round(float(fila["precio_mwh"]), 2),
            }
        )
    fecha_hoy = filas[0]["fecha_hora"].astimezone(ZONA_MADRID).date().isoformat()
    media = round(sum(h["precio_mwh"] for h in horas) / len(horas), 2)
    return {
        "fecha": fecha_hoy,
        "precio_medio_mwh": media,
        "horas": horas,
    }


@app.get("/luz/mejor-hora")
def luz_mejor_hora(horas: int = 1):
    if horas < 1 or horas > 12:
        raise HTTPException(
            status_code=400,
            detail="El parametro 'horas' debe estar entre 1 y 12.",
        )
    filas = obtener_precios_luz_hoy()
    if len(filas) < horas:
        raise HTTPException(
            status_code=404,
            detail=f"No hay suficientes horas registradas hoy para calcular una franja de {horas} horas.",
        )
    precios = [float(f["precio_mwh"]) for f in filas]
    idx, media_franja = mejor_franja(precios, horas)
    media_dia = sum(precios) / len(precios)
    ahorro_pct = (
        round(((media_dia - media_franja) / media_dia) * 100, 2)
        if media_dia > 0
        else 0.0
    )

    dt_inicio = filas[idx]["fecha_hora"].astimezone(ZONA_MADRID)
    dt_fin = filas[idx + horas - 1]["fecha_hora"].astimezone(ZONA_MADRID) + timedelta(hours=1)

    return {
        "fecha": dt_inicio.date().isoformat(),
        "franja_mas_barata": {
            "inicio": dt_inicio.strftime("%H:%M"),
            "fin": dt_fin.strftime("%H:%M"),
        },
        "precio_medio_mwh": round(media_franja, 2),
        "ahorro_vs_media_pct": ahorro_pct,
    }

@app.get("/ipc/grupos")
def ipc_grupos():
    filas = consultar(
        "SELECT DISTINCT grupo, provincia FROM ipc ORDER BY provincia, grupo"
    )
    if not filas:
        raise HTTPException(status_code=404, detail="Todavía no hay datos de IPC.")
    return {"series": filas}

@app.get("/ipc")
def get_ipc(
    grupo: str = "Índice general",
    provincia: str = "Valencia",
    desde: Optional[str] = None,
    hasta: Optional[str] = None,
):
    sql = """
        SELECT i.fecha, i.valor, v.var_mensual, v.var_interanual, v.media_movil_3m
        FROM ipc i
        LEFT JOIN ipc_variacion v USING (fecha, grupo, provincia)
        WHERE i.grupo = %s AND i.provincia = %s
    """
    parametros = [grupo, provincia]
    if desde:
        sql += " AND i.fecha >= %s"
        parametros.append(desde)
    if hasta:
        sql += " AND i.fecha <= %s"
        parametros.append(hasta)
    sql += " ORDER BY i.fecha"

    filas = consultar(sql, tuple(parametros))
    if not filas:
        raise HTTPException(
            status_code=404,
            detail=f"No hay datos de IPC para grupo='{grupo}' y provincia='{provincia}'.",
        )

    serie = [
        {
            "fecha": fila["fecha"].isoformat(),
            "valor": float(fila["valor"]),
            "var_mensual": float(fila["var_mensual"]) if fila["var_mensual"] is not None else None,
            "var_interanual": float(fila["var_interanual"]) if fila["var_interanual"] is not None else None,
            "media_movil_3m": float(fila["media_movil_3m"]) if fila["media_movil_3m"] is not None else None,
        }
        for fila in filas
    ]
    return {
        "grupo": grupo,
        "provincia": provincia,
        "serie": serie,
    }


@app.post("/presupuesto")
def simular_presupuesto(datos: PresupuestoRequest):
    gasto_total = round(715.0 + datos.gastos, 2)
    saldo = round(datos.ingresos - gasto_total, 2)
    avisos = []
    if saldo < 0:
        avisos.append("El gasto estimado supera tus ingresos mensuales.")
    elif saldo < datos.ingresos * 0.1:
        avisos.append("El gasto estimado supera el 90 % de tus ingresos mensuales.")
    return {
        "fecha_datos": "2026-11-01",
        "barrio": datos.barrio,
        "ingresos": datos.ingresos,
        "gasto_total_estimado": gasto_total,
        "saldo_estimado": saldo,
        "avisos": avisos,
    }


@app.post("/chat")
def chat(datos: ChatRequest):
    try:
        return responder(datos.mensaje)

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="El asistente no está disponible ahora mismo."
        )