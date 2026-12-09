from typing import Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="BolsilloUni API")


class PresupuestoRequest(BaseModel):
    ingresos: float
    gastos: float = 0.0
    barrio: str = "Benimaclet"


class ChatRequest(BaseModel):
    mensaje: str


@app.get("/health")
def health():
    return {"estado": "ok"}


@app.get("/luz/hoy")
def luz_hoy():
    return {
        "fecha": "2026-12-09",
        "precio_medio_mwh": 68.4,
        "horas": [
            {"fecha_hora": "2026-12-09T00:00:00", "precio_mwh": 52.1},
            {"fecha_hora": "2026-12-09T01:00:00", "precio_mwh": 45.8},
            {"fecha_hora": "2026-12-09T02:00:00", "precio_mwh": 42.3},
            {"fecha_hora": "2026-12-09T03:00:00", "precio_mwh": 41.2},
            {"fecha_hora": "2026-12-09T14:00:00", "precio_mwh": 74.5},
            {"fecha_hora": "2026-12-09T20:00:00", "precio_mwh": 115.0},
        ],
    }


@app.get("/luz/mejor-hora")
def luz_mejor_hora(horas: int = 1):
    if horas < 1 or horas > 12:
        raise HTTPException(status_code=400, detail="El parametro horas debe estar entre 1 y 12.")
    return {
        "fecha": "2026-12-09",
        "franja_mas_barata": {"inicio": "03:00", "fin": f"{3 + horas:02d}:00"},
        "precio_medio_mwh": 41.2,
        "ahorro_vs_media_pct": 38.5,
    }


@app.get("/ipc")
def get_ipc(
    grupo: str = "Alimentos",
    provincia: str = "Valencia",
    desde: Optional[str] = None,
    hasta: Optional[str] = None,
):
    return {
        "grupo": grupo,
        "provincia": provincia,
        "serie": [
            {"fecha": "2026-09-01", "valor": 118.4, "var_mensual": 0.4, "var_interanual": 3.1, "media_movil_3m": 3.0},
            {"fecha": "2026-10-01", "valor": 119.0, "var_mensual": 0.5, "var_interanual": 3.3, "media_movil_3m": 3.2},
        ],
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
    return {
        "respuesta": "Endpoint /chat operativo con datos de prueba.",
        "herramientas_usadas": [],
    }
