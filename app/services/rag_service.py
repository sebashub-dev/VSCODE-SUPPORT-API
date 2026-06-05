import asyncio
from pathlib import Path
import re
from google.genai import types
from app.services.ai_service import client
from app.database import chunks_exist, save_chunk
from app.exceptions import EmbeddingTimeoutException


async def generate_embedding(text: str, task_type: str = "RETRIEVAL_QUERY") -> list:
    try:
        result = await asyncio.wait_for(
                client.aio.models.embed_content(
                    model="gemini-embedding-2",
                    contents=text,
                    config=types.EmbedContentConfig(
                        task_type=task_type,
                        output_dimensionality=768
                    ),
                
            ), timeout=30.0
        )
    except asyncio.TimeoutError:
        raise EmbeddingTimeoutException()
    return result.embeddings[0].values

def load_documents() -> list[dict]:
    documents = list(Path("Information").glob("*.md"))
    ls = []

    for i in documents:
        with open(i,"r", encoding="utf-8") as f:
            content = f.read()

            content = re.sub(r'!\[.*?\]\(.*?\)', '', content)
            content = re.sub(r'\[([^\]]*)\]\([^\)]+\)', r'\1', content)
            content = re.sub(r'\n{3,}', '\n\n', content)

            ls.append({"filename": i.name, "content": content})
    
    return ls

def chunk_document(content: str, filename: str) -> list[dict]:
    ls = []
    cont = ""
    header = ""
    for line in content.splitlines(True):
        
        if line.startswith("#"):
            if cont:
                if len(cont) > 50:
                    ls.append({"header": header, "filename": filename, "content": cont})
                header = line
                cont = line + " "
            else:
                cont += line + " "
                header = line
        elif header:
            cont += line
    if len(cont) > 50:
        ls.append({"header": header, "filename": filename, "content": cont})
    return ls



async def index_documents(pool):
    if await chunks_exist(pool):
        return
    
    documents = load_documents()

    for i in documents:
        document_chunks = chunk_document(i["content"], i["filename"])
        for raw_chunk in document_chunks:
            embedding = await generate_embedding(raw_chunk["content"], "RETRIEVAL_DOCUMENT")
            await save_chunk(pool, raw_chunk["filename"], raw_chunk["header"], raw_chunk["content"], embedding)



