
import math
import json

from sqlalchemy.orm import Session

from app.database.models import KnowledgeSource, KnowledgeChunk
from app.services.embedding_service import generate_embedding


# Initial experimental relevance threshold
SIMILARITY_THRESHOLD = 0.70


def cosine_similarity(
    vector_a: list[float],
    vector_b: list[float]
) -> float:

    if len(vector_a) != len(vector_b):
        raise ValueError("Embedding dimensions do not match.")

    dot_product = sum(
        a * b for a, b in zip(vector_a, vector_b)
    )

    magnitude_a = math.sqrt(sum(a * a for a in vector_a))
    magnitude_b = math.sqrt(sum(b * b for b in vector_b))

    if magnitude_a == 0 or magnitude_b == 0:
        return 0.0

    return dot_product / (magnitude_a * magnitude_b)


def retrieve_relevant_chunks(
    db: Session,
    query: str,
    top_k: int = 3
) -> list[dict]:

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero.")

    # Step 1: Generate query embedding
    query_embedding = generate_embedding(query)

    # Step 2: Fetch chunks from verified sources only
    results = (
        db.query(KnowledgeChunk, KnowledgeSource)
        .join(
            KnowledgeSource,
            KnowledgeChunk.source_id == KnowledgeSource.id
        )
        .filter(KnowledgeSource.is_verified == 1)
        .all()
    )

    ranked_results = []

    # Step 3: Calculate similarity scores
    for chunk, source in results:

        stored_embedding = (
            json.loads(chunk.embedding)
            if isinstance(chunk.embedding, str)
            else chunk.embedding
        )

        score = cosine_similarity(
            query_embedding,
            stored_embedding
        )

        ranked_results.append({
            "chunk_id": chunk.id,
            "content": chunk.content,
            "similarity_score": round(score, 4),
            "source_title": source.title,
            "authority": source.authority,
            "source_url": source.source_url
        })

    # Step 4: Rank chunks by similarity
    ranked_results.sort(
        key=lambda item: item["similarity_score"],
        reverse=True
    )

    # Step 5: Filter irrelevant chunks
    relevant_results = [
        item for item in ranked_results
        if item["similarity_score"] >= SIMILARITY_THRESHOLD
    ]

    # Step 6: Return only the most relevant chunks
    return relevant_results[:top_k]
