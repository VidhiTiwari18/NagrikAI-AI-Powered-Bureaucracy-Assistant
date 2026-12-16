
from app.core.gemini_client import client


EMBEDDING_MODEL = "gemini-embedding-001"


def generate_embedding(text: str) -> list[float]:
    """
    Convert text into a numerical embedding using Gemini.
    """

    if not text or not text.strip():
        raise ValueError("Text cannot be empty.")

    response = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=text.strip(),
        config={
            "output_dimensionality": 768,
        },
    )

    if not response.embeddings:
        raise RuntimeError("Gemini returned no embedding.")

    values = response.embeddings[0].values

    if not values:
        raise RuntimeError("Embedding vector is empty.")

    return [float(value) for value in values]
