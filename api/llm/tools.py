
def consultar_ipc(grupo: str, provincia: str) -> dict:
    """
    Consulta el IPC por grupo de gasto y provincia.

    Args:
        grupo: Grupo de gasto, por ejemplo Alimentos.
        provincia: Provincia que se quiere consultar.
    """

    print(f"[TOOL CALL] consultar_ipc({grupo}, {provincia})")

    if grupo.lower() != "alimentos" or provincia.lower() != "valencia":
        return {"error": "No hay datos disponibles"}

    # Datos simulados para la prueba
    return {
        "simulado": True,
        "grupo": "Alimentos",
        "provincia": "Valencia",
        "serie": [
            {
                "fecha": "2026-10-01",
                "valor": 119.0,
                "var_interanual": 3.3
            }
        ]
    }
