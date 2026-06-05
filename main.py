from fastapi import FastAPI
from app.controllers.chat_controller import router
from app.database import init_db, create_pool
from contextlib import asynccontextmanager
from app.services.rag_service import index_documents
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(funcName)s: %(message)s"
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:

        pool = await create_pool()
        await init_db(pool)
        app.state.pool = pool
        await index_documents(pool)
        logger.info("App iniciada correctamente")
        
    except Exception as e:
        logger.critical(f"Error critico de arranque: {type(e).__name__}", exc_info=True)
        raise RuntimeError(f"Error critico de arranque: {type(e).__name__}")
    yield
    await pool.close()

app = FastAPI(lifespan=lifespan)
app.include_router(router)