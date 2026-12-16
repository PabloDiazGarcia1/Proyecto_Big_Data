import os
import sys
from datetime import date

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from fastapi.testclient import TestClient
import main

cliente = TestClient(main.app)


def test_health():
    respuesta = cliente.get("/health")
    assert respuesta.status_code == 200
    assert respuesta.json() == {"estado": "ok"}


def test_ipc_sin_datos_da_404(monkeypatch):
    monkeypatch.setattr(main, "consultar", lambda sql, parametros=(): [])
    respuesta = cliente.get("/ipc")
    assert respuesta.status_code == 404


def test_ipc_con_datos(monkeypatch):
    monkeypatch.setattr(
        main,
        "consultar",
        lambda sql, parametros=(): [
            {
                "fecha": date(2026, 10, 1),
                "valor": 119.0,
                "var_mensual": 0.5,
                "var_interanual": 3.3,
                "media_movil_3m": 3.2,
            }
        ],
    )
    respuesta = cliente.get("/ipc")
    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert datos["grupo"] == "Índice general"
    assert datos["provincia"] == "Valencia"
    assert datos["serie"][0]["valor"] == 119.0


def test_ipc_grupos(monkeypatch):
    monkeypatch.setattr(
        main,
        "consultar",
        lambda sql, parametros=(): [
            {"grupo": "Índice general", "provincia": "Valencia"}
        ],
    )
    respuesta = cliente.get("/ipc/grupos")
    assert respuesta.status_code == 200
    assert respuesta.json()["series"][0]["grupo"] == "Índice general"


def test_luz_mejor_hora_parametro_invalido():
    respuesta = cliente.get("/luz/mejor-hora?horas=0")
    assert respuesta.status_code == 400


def test_presupuesto():
    respuesta = cliente.post(
        "/presupuesto",
        json={"ingresos": 900.0, "gastos": 100.0, "barrio": "Benimaclet"},
    )
    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert datos["gasto_total_estimado"] == 815.0
    assert datos["saldo_estimado"] == 85.0
