# VS Code Support API

API REST que responde preguntas técnicas sobre VS Code usando RAG (Retrieval-Augmented Generation). El sistema indexa documentación oficial de VS Code y usa búsqueda semántica para encontrar contexto relevante antes de generar respuestas precisas con los modelos de Google.

## Tecnologías

- **Python** + **FastAPI**
- **PostgreSQL** + **pgvector** — base de datos vectorial para búsqueda semántica
- **Google Gemini** — embeddings + generación de respuestas
- **asyncpg** — driver async para PostgreSQL
- **Docker** — contenedor de PostgreSQL

## Arquitectura

```
Pregunta del usuario
        ↓
Generar embedding (gemini-embedding-2)
        ↓
Buscar chunks similares en PostgreSQL (pgvector)
        ↓
Mandar contexto + pregunta a Gemini (gemini-3.1-flash-lite)
        ↓
Retornar respuesta
```

## Requisitos previos

- Python 3.12+
- Docker Desktop
- API key de Google AI Studio

## Instalación

1. Clonar el repositorio
```bash
git clone <https://github.com/sebashub-dev/VSCODE-SUPPORT-API>
cd vscode-support-api
```

2. Crear y activar el entorno virtual
```bash
python -m venv venv
.\venv\Scripts\Activate.ps1
```

3. Instalar dependencias
```bash
pip install -r requirements.txt
```

## Variables de entorno

Crear un archivo `.env` en la raíz del proyecto:

```
DB_HOST=
DB_PORT=
DB_NAME=
DB_USER=
DB_PASSWORD=
GEMINI_API_KEY=
```

## Cómo correrlo

1. Levantar la base de datos
```bash
docker-compose up -d
```

2. Levantar el servidor
```bash
uvicorn main:app --reload
```

Al primer arranque el sistema indexa automáticamente la documentación de VS Code. Los arranques siguientes omiten este paso.

## API

**POST** `/documentation-help`

Request:
```json
{
  "message": "¿Cómo renombro una variable en VS Code?"
}
```

Response:
```json
{
  "response": "Para renombrar un símbolo presiona F2..."
}
```

## Estructura del proyecto

```
vscode-support-api/
├── main.py
├── docker-compose.yml
├── Information/          ← Documentación markdown de VS Code
└── app/
    ├── config.py
    ├── database.py
    ├── exceptions.py
    ├── controllers/
    │   └── chat_controller.py
    │   └──models/
    │       └── chat_model.py
    └── services/
        ├── ai_service.py
        └── rag_service.py
```

## Cómo funciona el RAG

1. Al arrancar, los archivos markdown de `Information/` se cargan, limpian y dividen en chunks por headers
2. Cada chunk se convierte a un vector de 768 dimensiones con Google Embeddings
3. Los vectores se guardan en PostgreSQL con la extensión pgvector
4. En cada consulta, la pregunta también se vectoriza y se recuperan los 5 chunks más similares
5. Esos chunks se mandan como contexto a Gemini para generar una respuesta precisa