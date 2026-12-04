import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")


def crear_cliente():
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("No se ha configurado GEMINI_API_KEY")

    return genai.Client(api_key=api_key)
