
from datetime import date

from google.genai import types

from .client import crear_cliente, MODEL

from .tools import (
    consultar_ipc,
    consultar_luz_hoy,
    mejor_hora_luz,
    simular_presupuesto,
    consultar_grupos_ipc
)


def obtener_prompt():
    return f"""
Eres el asistente de BolsilloUni.
La fecha actual es {date.today().isoformat()}.

Tu objetivo es ayudar a estudiantes con información
sobre precios, electricidad, IPC y gastos mensuales.

Responde siempre en español.

Utiliza las herramientas disponibles para responder
preguntas que requieran datos económicos.

Utiliza únicamente los datos recibidos de las
herramientas y los proporcionados por el usuario.

No inventes cifras, precios ni fechas.

Indica siempre la fecha de los datos.
Si no está disponible, acláralo.

Si los datos son simulados, indícalo claramente.

Si la fecha de los datos es diferente de la fecha
actual, no afirmes que corresponden a hoy.

Si una herramienta devuelve un error, informa de
que no hay datos disponibles. No inventes cifras.

Si la pregunta es ambigua, pide una aclaración.

Si la pregunta está fuera de tema, explica que
solo puedes ayudar con precios y gastos de estudiantes.

Para consultar el IPC necesitas grupo, provincia
y un intervalo de fechas.

Utiliza los nombres exactos de las series del INE.

Utiliza consultar_grupos_ipc antes de consultar el IPC
para descubrir los nombres exactos de grupos y provincias.

Utiliza únicamente los nombres devueltos por esta herramienta.

Si un grupo no existe para la provincia solicitada,
informa al usuario de que no hay datos disponibles.

No asumas que todos los grupos están disponibles
en todas las provincias.

Nunca inventes nombres de series.

Para consultas sobre alimentación utiliza
"Alimentos y bebidas no alcohólicas".

Si el usuario solicita un grupo inexistente,
informa de que no hay datos disponibles.
No inventes nombres de grupos ni provincias.

Distingue entre el valor del índice, la variación
mensual y la variación interanual.
No confundas la variación interanual con la
variación acumulada durante el año.

Para consultar la mejor hora de electricidad,
utiliza una hora por defecto si no se especifica otra.

El número de horas debe estar entre 1 y 12.

Los precios de electricidad se expresan en euros
por MWh.

Para simular un presupuesto necesitas ingresos,
gastos adicionales y barrio.

Si falta alguno de esos datos, pregunta al usuario.
Nunca inventes los gastos ni el barrio.

Los resultados de presupuesto son estimaciones,
no gastos reales garantizados del usuario.

No presentes el presupuesto como un dato exacto
ni garantices que los ingresos serán suficientes.
"""


HERRAMIENTAS = {
    "consultar_ipc": consultar_ipc,
    "consultar_luz_hoy": consultar_luz_hoy,
    "mejor_hora_luz": mejor_hora_luz,
    "simular_presupuesto": simular_presupuesto,
    "consultar_grupos_ipc": consultar_grupos_ipc,
}


def responder(mensaje: str) -> dict:
    """Genera una respuesta utilizando Gemini y las herramientas."""

    cliente = crear_cliente()

    herramientas_usadas = []

    config = types.GenerateContentConfig(
        tools=list(HERRAMIENTAS.values()),
        temperature=0,
        system_instruction=obtener_prompt(),
        automatic_function_calling=types.AutomaticFunctionCallingConfig(
            disable=True
        )
    )

    contenidos = [
        types.Content(
            role="user",
            parts=[types.Part.from_text(text=mensaje)]
        )
    ]

    for _ in range(10):

        respuesta = cliente.models.generate_content(
            model=MODEL,
            contents=contenidos,
            config=config
        )

        llamadas = respuesta.function_calls

        if not llamadas:
            if not respuesta.text:
                raise RuntimeError(
                    "Gemini no ha generado una respuesta"
                )

            return {
                "respuesta": respuesta.text,
                "herramientas_usadas": herramientas_usadas
            }

        contenidos.append(respuesta.candidates[0].content)

        resultados = []

        for llamada in llamadas:

            nombre = llamada.name
            argumentos = dict(llamada.args or {})

            if nombre not in HERRAMIENTAS:
                resultado = {
                    "error": "Herramienta no disponible"
                }

            else:
                try:
                    if nombre not in herramientas_usadas:
                        herramientas_usadas.append(nombre)

                    resultado = HERRAMIENTAS[nombre](
                        **argumentos
                    )

                except Exception:
                    resultado = {
                        "error": "No hay datos disponibles ahora mismo"
                    }

            resultados.append(
                types.Part.from_function_response(
                    name=nombre,
                    response=resultado
                )
            )

        contenidos.append(
            types.Content(
                role="tool",
                parts=resultados
            )
        )

    raise RuntimeError(
        "Se ha alcanzado el limite de llamadas a Gemini"
    )
