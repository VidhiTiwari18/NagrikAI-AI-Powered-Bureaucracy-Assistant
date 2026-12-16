
from sqlalchemy.orm import Session

from app.database.models import KnowledgeSource, KnowledgeChunk
from app.services.embedding_service import generate_embedding


def split_into_chunks(
    text: str,
    chunk_size: int = 1000,
    overlap: int = 200,
) -> list[str]:

    if not text or not text.strip():
        raise ValueError("Knowledge text cannot be empty.")

    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("Invalid chunk size or overlap.")

    text = text.strip()
    chunks = []

    start = 0

    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = end - overlap

    return chunks


def ingest_knowledge(
    db: Session,
    title: str,
    authority: str,
    source_url: str,
    content: str,
    is_verified: bool = False,
) -> dict:

    if not title.strip() or not authority.strip():
        raise ValueError("Title and authority are required.")

    if not content or not content.strip():
        raise ValueError("Source content cannot be empty.")

    existing = (
        db.query(KnowledgeSource)
        .filter(
            KnowledgeSource.title == title,
            KnowledgeSource.source_url == source_url,
        )
        .first()
    )

    if existing:
        raise ValueError("This knowledge source already exists.")

    chunks = split_into_chunks(content)

    try:
        source = KnowledgeSource(
            title=title,
            authority=authority,
            source_url=source_url,
            is_verified=1 if is_verified else 0,
        )

        db.add(source)
        db.flush()

        for index, chunk_text in enumerate(chunks):

            embedding = generate_embedding(chunk_text)

            if len(embedding) != 768:
                raise ValueError(
                    "Unexpected embedding dimension."
                )

            knowledge_chunk = KnowledgeChunk(
                source_id=source.id,
                chunk_index=index,
                content=chunk_text,
                embedding=embedding,
            )

            db.add(knowledge_chunk)

        db.commit()

        return {
            "source_id": source.id,
            "title": source.title,
            "total_chunks": len(chunks),
            "status": "success",
        }

    except Exception:
        db.rollback()
        raise
