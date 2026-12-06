class EmbeddingTimeoutException(Exception):
    def __init__(self):
        super().__init__("Timeout generando embedding")

class GenerateContentTimeoutException(Exception):
    def __init__(self):
        super().__init__("Timeout generando respuesta del modelo de lenguaje")