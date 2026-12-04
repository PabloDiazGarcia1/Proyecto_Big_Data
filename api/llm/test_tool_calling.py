
from google.genai import types
from .client import crear_cliente, MODEL
from .tools import consultar_ipc


def main():
    cliente = crear_cliente()

    pregunta = "¿Cuánto ha subido el IPC de alimentación en Valencia?"

    respuesta = cliente.models.generate_content(
        model=MODEL,
        contents=pregunta,
        config=types.GenerateContentConfig(
            tools=[consultar_ipc],
            temperature=0,
            system_instruction=(
                "Eres el asistente de BolsilloUni. "
                "Consulta las herramientas antes de responder. "
                "Responde en español utilizando solo los datos recibidos. "
                "No inventes cifras. "
                "Indica la fecha de los datos. "
                "Indica si los datos son simulados."
            )
        )
    )

    print("Pregunta:", pregunta)
    print("Respuesta:", respuesta.text)


if __name__ == "__main__":
    main()
