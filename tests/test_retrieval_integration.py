
import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.database import Base
from app.database.models import KnowledgeSource, KnowledgeChunk
from app.services import retrieval_service


@pytest.fixture
def test_db():
    """Create an isolated in-memory SQLite database."""

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )

    Base.metadata.create_all(bind=engine)

    db = TestingSessionLocal()

    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def add_source(db, title, is_verified):
    source = KnowledgeSource(
        title=title,
        authority="Ministry of External Affairs",
        source_url="https://www.passportindia.gov.in/",
        is_verified=is_verified,
    )

    db.add(source)
    db.flush()

    return source


def add_chunk(db, source, content, embedding):
    chunk = KnowledgeChunk(
        source_id=source.id,
        chunk_index=0,
        content=content,
        embedding=embedding,
    )

    db.add(chunk)
    db.flush()

    return chunk


def test_retrieval_uses_real_database_and_verified_sources(
    test_db,
    monkeypatch,
):
    """Only verified, category-matching sources should be retrieved."""

    verified_source = add_source(
        test_db,
        "Passport Seva - Proof of Present Address",
        1,
    )

    unverified_source = add_source(
        test_db,
        "Passport Seva - Proof of Present Address - Unverified",
        0,
    )

    unrelated_source = add_source(
        test_db,
        "Passport Seva - Proof of Date of Birth",
        1,
    )

    verified_chunk = add_chunk(
        test_db,
        verified_source,
        "A valid address proof is required for passport applications.",
        [1.0, 0.0, 0.0],
    )

    add_chunk(
        test_db,
        unverified_source,
        "This unverified address information must not be retrieved.",
        [1.0, 0.0, 0.0],
    )

    add_chunk(
        test_db,
        unrelated_source,
        "This is date of birth information, not address information.",
        [1.0, 0.0, 0.0],
    )

    test_db.commit()

    monkeypatch.setattr(
        retrieval_service,
        "generate_embedding",
        lambda query: [1.0, 0.0, 0.0],
    )

    results = retrieval_service.retrieve_relevant_chunks(
        test_db,
        "Which documents prove my present address?",
        top_k=3,
    )

    assert len(results) == 1

    result = results[0]

    assert result["chunk_id"] == verified_chunk.id
    assert result["content"] == (
        "A valid address proof is required for passport applications."
    )
    assert result["source_title"] == verified_source.title
    assert result["authority"] == "Ministry of External Affairs"
    assert result["similarity_score"] == 1.0

    returned_source_titles = [
        item["source_title"] for item in results
    ]

    assert unverified_source.title not in returned_source_titles
    assert unrelated_source.title not in returned_source_titles


def test_retrieval_returns_empty_when_only_unverified_source_exists(
    test_db,
    monkeypatch,
):
    """Unverified sources must never provide official guidance."""

    source = add_source(
        test_db,
        "Passport Seva - Proof of Present Address",
        0,
    )

    add_chunk(
        test_db,
        source,
        "Unverified address information.",
        [1.0, 0.0, 0.0],
    )

    test_db.commit()

    monkeypatch.setattr(
        retrieval_service,
        "generate_embedding",
        lambda query: [1.0, 0.0, 0.0],
    )

    results = retrieval_service.retrieve_relevant_chunks(
        test_db,
        "Which documents prove my present address?",
    )

    assert results == []


def test_retrieval_returns_correct_source_metadata(
    test_db,
    monkeypatch,
):
    """Retrieved chunks should preserve their official source metadata."""

    source = add_source(
        test_db,
        "Passport Seva - Proof of Present Address",
        1,
    )

    add_chunk(
        test_db,
        source,
        "Address proof information.",
        [1.0, 0.0, 0.0],
    )

    test_db.commit()

    monkeypatch.setattr(
        retrieval_service,
        "generate_embedding",
        lambda query: [1.0, 0.0, 0.0],
    )

    results = retrieval_service.retrieve_relevant_chunks(
        test_db,
        "Which documents prove my present address?",
    )

    assert len(results) == 1

    assert results[0]["source_title"] == source.title
    assert results[0]["authority"] == source.authority
    assert results[0]["source_url"] == source.source_url
