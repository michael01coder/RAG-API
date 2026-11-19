from sentence_transformers import SentenceTransformer


class EmbeddingService:
    _model = SentenceTransformer("all-MiniLM-L6-v2")

    @classmethod
    def generate_embedding(cls, text: str):
        if not text.strip():
            return [0.0] * 384

        embedding_vector = cls._model.encode(text, normalize_embeddings=True)
        return embedding_vector.tolist()

    @classmethod
    def generate_embeddings_batch(cls, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []

        vectors = cls._model.encode(texts, normalize_embeddings=True)
        return [v.tolist() for v in vectors]


        