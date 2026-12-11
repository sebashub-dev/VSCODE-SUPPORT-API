import asyncpg
from app.config import DB_HOST, DB_NAME, DB_PASSWORD, DB_PORT, DB_USER

async def create_pool():
    return await asyncpg.create_pool(
        host=DB_HOST,
        port=int(DB_PORT),
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        min_size=1,
        max_size=10,
        timeout=5.0,
        max_inactive_connection_lifetime=300.0,
        command_timeout=10.0
    )


async def init_db(pool):
    async with pool.acquire() as conn:
        await conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS chunks (
            id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            filename TEXT NOT NULL,
            header TEXT NOT NULL,
            content TEXT NOT NULL,
            embedding vector(768)  )
            """)


async def save_chunk(pool, filename, header, content, embedding):
    async with pool.acquire() as conn:
        await conn.execute( 
            "INSERT INTO chunks (filename, header, content, embedding) VALUES ($1, $2, $3, $4)",
            filename, header, content, str(embedding) )
        

async def search_chunks(pool, embedding, limit=5, max_distance=0.38):
    async with pool.acquire() as conn:
        return await conn.fetch("""
            SELECT header, content, (embedding <=> $1) AS distance
            FROM chunks
            WHERE (embedding <=> $1) <= $2
            ORDER BY distance
            LIMIT $3::int
            """, str(embedding), max_distance, limit)
    
async def chunks_exist(pool):
    async with pool.acquire() as conn:
        return await conn.fetchval("SELECT COUNT(*) FROM chunks")
       