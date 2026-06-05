from fastapi import HTTPException, status

class EmbeddingTimeoutException(HTTPException):
    def __init__(self):
        super().__init__(detail="Timeout generando embedding")

class GenerateContentTimeoutException(HTTPException):
    def __init__(self):
        super().__init__(detail="Timeout generando respuesta del modelo de lenguaje")