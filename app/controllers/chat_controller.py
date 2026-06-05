import asyncio
import asyncpg
from fastapi import APIRouter, Request, HTTPException
from app.services import rag_service, ai_service
from app.models.chat_model import ChatRequest
from app.database import search_chunks
from app.exceptions import EmbeddingTimeoutException, GenerateContentTimeoutException
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/documentation-help")
async def chat( request: Request, body: ChatRequest):
    pool = getattr(request.app.state, "pool", None)
    if pool is None:
        raise HTTPException(status_code=503, detail="Ha ocurrido un error por favor intentelo mas tarde")
    
    try:

        embedding = await rag_service.generate_embedding(body.message)
        logger.info("Embedding generado, buscando en la base de datos...")
        chunks = await search_chunks(pool, embedding)
        logger.info("Chunks encontrados, consultando al modelo de lenguaje...")
        return await ai_service.get_response(body.message, chunks)
    
    except asyncio.TimeoutError as e:
        logger.error(f"Timeout en la solicitud DataBase: {type(e).__name__}")
        raise HTTPException(status_code=503, detail="Ha ocurrido un error")
    except (asyncpg.PostgresConnectionError, asyncpg.TooManyConnectionsError) as e:
        logger.error(f"Postgres no responde: {type(e).__name__}")
        raise HTTPException(status_code=503, detail="Ha ocurrido un error por favor intentelo mas tarde")
    except (EmbeddingTimeoutException, GenerateContentTimeoutException) as e:
        logger.error(f"Timeout en la solicitud AI: {type(e).__name__}")
        raise HTTPException(status_code=504, detail="Ha ocurrido un error")
    except Exception as e:
        logger.error(f"Error inesperado: {type(e).__name__}", exc_info=True)
        raise HTTPException(status_code=500, detail="Ha ocurrido un error inesperado")