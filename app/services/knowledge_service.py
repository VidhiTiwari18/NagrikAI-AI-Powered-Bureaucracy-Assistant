
from sqlalchemy.orm import Session

from app.database.models import KnowledgeChunk, KnowledgeSource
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
            print(
                f"Generating embedding for chunk {index + 1}/{len(chunks)}...",
                flush=True,
            )

            embedding = generate_embedding(chunk_text)

            if len(embedding) != 768:
                raise ValueError("Unexpected embedding dimension.")

            db.add(
                KnowledgeChunk(
                    source_id=source.id,
                    chunk_index=index,
                    content=chunk_text,
                    embedding=embedding,
                )
            )

            print(
                f"Chunk {index + 1}/{len(chunks)} completed.",
                flush=True,
            )

        db.commit()

        print("All chunks stored successfully.", flush=True)

        return {
            "source_id": source.id,
            "title": source.title,
            "total_chunks": len(chunks),
            "status": "success",
        }

    except Exception:
        db.rollback()
        raise


def replace_knowledge_source(
    db: Session,
    title: str,
    authority: str,
    source_url: str,
    content: str,
    is_verified: bool = True,
) -> dict:
    """
    Safely create or update a knowledge source.

    Creates a new source if it does not exist.

    For existing sources, generates all new embeddings
    before deleting old chunks and preserves the source ID.
    """

    if not title.strip() or not authority.strip():
        raise ValueError("Title and authority are required.")

    if not content or not content.strip():
        raise ValueError("Source content cannot be empty.")

    source = (
        db.query(KnowledgeSource)
        .filter(
            KnowledgeSource.title == title,
            KnowledgeSource.source_url == source_url,
        )
        .first()
    )

    # Support fresh databases, including cloud deployments.
    if source is None:
        return ingest_knowledge(
            db=db,
            title=title,
            authority=authority,
            source_url=source_url,
            content=content,
            is_verified=is_verified,
        )

    chunks = split_into_chunks(content)
    new_embeddings = []

    try:
        # Generate all embeddings before modifying existing chunks.

        for index, chunk_text in enumerate(chunks):
            print(
                f"Generating replacement embedding "
                f"{index + 1}/{len(chunks)}...",
                flush=True,
            )

            embedding = generate_embedding(chunk_text)

            if len(embedding) != 768:
                raise ValueError("Unexpected embedding dimension.")

            new_embeddings.append(embedding)

            print(
                f"Replacement chunk {index + 1}/{len(chunks)} completed.",
                flush=True,
            )

        # Modify the database only after all embeddings succeed.

        db.query(KnowledgeChunk).filter(
            KnowledgeChunk.source_id == source.id
        ).delete(synchronize_session=False)

        source.authority = authority
        source.source_url = source_url
        source.is_verified = 1 if is_verified else 0

        for index, chunk_text in enumerate(chunks):
            db.add(
                KnowledgeChunk(
                    source_id=source.id,
                    chunk_index=index,
                    content=chunk_text,
                    embedding=new_embeddings[index],
                )
            )

        db.commit()

        print(
            "Existing knowledge source updated successfully.",
            flush=True,
        )

        return {
            "source_id": source.id,
            "title": source.title,
            "total_chunks": len(chunks),
            "status": "updated",
        }

    except Exception:
        db.rollback()
        raise
