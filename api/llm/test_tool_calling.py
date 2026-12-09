
from datetime import date
from google.genai import types

from .client import crear_cliente, MODEL

from .tools import (
    consultar_ipc,
    consultar_luz_hoy,
    mejor_hora_luz,
    simular_presupuesto
)


SYSTEM_PROMPT = f"""
Eres el asistente de BolsilloUni.
La fecha actual es {date.today().isoformat()}.

Tu objetivo es ayudar a estudiantes con información
sobre precios, electricidad, IPC y gastos mensuales.

Responde siempre en español.

Consulta las herramientas antes de responder
preguntas que requieran datos económicos.

Utiliza únicamente los datos recibidos de las
herramientas y los proporcionados por el usuario.

No inventes cifras ni fechas.

Indica siempre la fecha de los datos.
Si no está disponible, acláralo.

Si los datos son simulados, indícalo claramente.
No presentes datos históricos como actuales.

Si una herramienta devuelve un error, informa de
que no hay datos disponibles. No inventes cifras
ni reutilices resultados antiguos como actuales.

Si la pregunta es ambigua, pide una aclaración.

Si la pregunta está fuera de tema, explica que
solo puedes ayudar con precios y gastos de estudiantes.

Para consultar el IPC necesitas grupo, provincia
y un intervalo de fechas.

Para consultar la mejor hora de electricidad,
utiliza una hora por defecto si no se especifica otra.

Los precios de electricidad se expresan en euros
por MWh.

Para simular un presupuesto necesitas ingresos,
gastos adicionales y barrio.

Si falta alguno de esos datos, pregunta al usuario.
Nunca inventes los gastos ni el barrio.
"""


def main():
    cliente = crear_cliente()

    chat = cliente.chats.create(
        model=MODEL,
        config=types.GenerateContentConfig(
            tools=[
                consultar_ipc,
                consultar_luz_hoy,
                mejor_hora_luz,
                simular_presupuesto
            ],
            temperature=0,
            system_instruction=SYSTEM_PROMPT
        )
    )

    print("Asistente BolsilloUni")
    print("Escribe 'salir' para terminar.")

    while True:
        pregunta = input("\nPregunta: ").strip()

        if pregunta.lower() == "salir":
            break

        if not pregunta:
            continue

        try:
            respuesta = chat.send_message(pregunta)

            print("\nRespuesta:", respuesta.text)

        except Exception as error:
            print("Error:", type(error).__name__)


if __name__ == "__main__":
    main()
