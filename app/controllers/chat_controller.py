import asyncio
import asyncpg
from fastapi import APIRouter, Request, HTTPException
from app.services import rag_service, ai_service
from app.models.chat_model import ChatRequest, ChatResponse
from app.database import search_chunks
from app.exceptions import EmbeddingTimeoutException, GenerateContentTimeoutException
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/documentation-help", response_model=ChatResponse)
async def chat(request: Request, body: ChatRequest):
    pool = getattr(request.app.state, "pool", None)
    if pool is None:
        raise HTTPException(status_code=503, detail="An error occurred, please try again later")
    
    try:

        embedding = await rag_service.generate_embedding(body.message)
        logger.info("Embedding generated, querying database...")
        chunks = await search_chunks(pool, embedding)
        distances = [round(c["distance"], 4) for c in chunks]
        logger.info(f"Retrieved {len(chunks)} chunks (distances={distances}), querying language model...")
        answer = await ai_service.get_response(body.message, chunks)
        return ChatResponse(response=answer)
    
    except asyncio.TimeoutError as e:
        logger.error(f"Database request timed out: {type(e).__name__}")
        raise HTTPException(status_code=503, detail="An error occurred")
    except (asyncpg.PostgresConnectionError, asyncpg.TooManyConnectionsError) as e:
        logger.error(f"PostgreSQL connection error: {type(e).__name__}")
        raise HTTPException(status_code=503, detail="An error occurred, please try again later")
    except (EmbeddingTimeoutException, GenerateContentTimeoutException) as e:
        logger.error(f"AI service request timed out: {type(e).__name__}")
        raise HTTPException(status_code=504, detail="An error occurred")
    except Exception as e:
        logger.error(f"Unexpected error: {type(e).__name__}", exc_info=True)
        raise HTTPException(status_code=500, detail="An unexpected error occurred")