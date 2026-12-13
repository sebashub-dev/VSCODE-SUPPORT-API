# VS Code Support API

REST API that answers technical questions about Visual Studio Code using RAG (Retrieval-Augmented Generation). The system indexes official VS Code documentation and uses semantic search to retrieve relevant context before generating accurate answers with Google Gemini models.

## Demo

![VS Code Support API Demo](assets/demo.gif)

## Tech Stack

- **Python** + **FastAPI**
- **PostgreSQL** + **pgvector** — vector database for semantic search
- **Google Gemini** — embeddings + response generation
- **asyncpg** — async PostgreSQL driver
- **Docker** — PostgreSQL container

## Architecture

```
User question
        ↓
Generate embedding (gemini-embedding-2)
        ↓
Search similar chunks in PostgreSQL (pgvector)
        ↓
Send context + question to Gemini (gemini-3.5-flash-lite)
        ↓
Return response
```

## Prerequisites

- Python 3.12+
- Docker Desktop
- Google AI Studio API key

## Installation

1. Clone the repository
```bash
git clone https://github.com/sebashub-dev/VSCODE-SUPPORT-API
cd VSCODE-SUPPORT-API
```

2. Create and activate the virtual environment (Windows PowerShell)
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

3. Install dependencies
```bash
pip install -r requirements.txt
```

## Environment Variables

Create a `.env` file in the project root:

```env
DB_HOST=
DB_PORT=
DB_NAME=
DB_USER=
DB_PASSWORD=
GEMINI_API_KEY=
```

## Running the Project

1. Start the database
```bash
docker compose up -d
```

2. Start the server
```bash
uvicorn main:app --reload
```

On the first startup, the system automatically indexes the VS Code documentation. Subsequent startups skip this step.

## API

**POST** `/documentation-help`

Supports questions in **English** and **Spanish** (responds in the same language as the request).

Request:
```json
{
  "message": "How do I rename a variable in VS Code?"
}
```

Response:
```json
{
  "response": "To rename a symbol, press F2..."
}
```

## Project Structure

```
VSCODE-SUPPORT-API/
├── main.py
├── docker-compose.yml
├── requirements.txt
├── Information/          ← VS Code markdown documentation
└── app/
    ├── config.py
    ├── database.py
    ├── exceptions.py
    ├── controllers/
    │   └── chat_controller.py
    ├── models/
    │   └── chat_model.py
    └── services/
        ├── ai_service.py
        └── rag_service.py
```

## How the RAG Works

1. On startup, the markdown files in `Information/` are loaded, cleaned, and split into chunks by headers.
2. Each chunk is converted into a 768-dimensional vector using Google Embeddings.
3. Vectors are stored in PostgreSQL with the `pgvector` extension.
4. On each request, the user's question is vectorized and the top 5 most similar chunks are retrieved.
5. Those chunks are passed as context to Gemini to generate an accurate, concise answer.
