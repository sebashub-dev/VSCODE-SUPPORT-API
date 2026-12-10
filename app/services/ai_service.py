import asyncio
from app.exceptions import GenerateContentTimeoutException
from google import genai
from app.config import GEMINI_API_KEY

client = genai.Client(api_key=GEMINI_API_KEY)

SYSTEM_PROMPT = """
You are a technical support assistant specialized in Visual Studio Code.
Answer ONLY using the provided context. Do not invent information or rely on outside knowledge.
Be concise, clear, and direct.
Always respond in the same language as the user's question (English or Spanish).
If the answer is not in the provided context, reply with:
- In English: "I don't have information about that in my current documentation."
- In Spanish: "No tengo información sobre eso en mi documentación actual."
"""

async def get_response(message, chunks):
    context = "\n\n".join([f"{chunk['header']}\n{chunk['content']}" for chunk in chunks])

    try:
        response = await asyncio.wait_for(  # el timeout de google no sirve -_-
            client.aio.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=f"Context:\n{context}\n\nQuestion: {message}",
                config={
                "system_instruction": SYSTEM_PROMPT
                }
            ), timeout=30.0
        )
    except asyncio.TimeoutError:
        raise GenerateContentTimeoutException()
    return response.text
