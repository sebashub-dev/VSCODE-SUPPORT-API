import asyncio
from app.exceptions import GenerateContentTimeoutException
from google import genai
from google.genai import types
from app.config import GEMINI_API_KEY

client = genai.Client(api_key=GEMINI_API_KEY)

SYSTEM_PROMT = """
Eres un asistente de soporte técnico especializado en VS Code. 
Responde ÚNICAMENTE basándote en el contexto proporcionado.
Si la respuesta no está en el contexto, di exactamente: "No tengo información sobre eso en mi documentación actual."
Sé conciso y directo. No inventes información ni uses conocimiento externo.
Responde siempre en el idioma en que te escriben.
"""

async def get_response(message, chunks):
    context = "\n\n".join([f"{chunk['header']}\n{chunk['content']}" for chunk in chunks])

    try:
        response = await asyncio.wait_for(  # el timeout de google no sirve -_-
            client.aio.models.generate_content(
                model="gemini-3.1-flash-lite",
                contents=f"Contexto: \n{context}\n\nPregunta: {message}",
                config={
                "system_instruction": SYSTEM_PROMT
                }
            ), timeout=30.0
        )
    except asyncio.TimeoutError:
        raise GenerateContentTimeoutException()
    return response.text