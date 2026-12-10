class EmbeddingTimeoutException(Exception):
    def __init__(self):
        super().__init__("Timeout while generating embedding")

class GenerateContentTimeoutException(Exception):
    def __init__(self):
        super().__init__("Timeout while generating response from language model")