
import pytest

from types import SimpleNamespace
from unittest.mock import Mock

from app.services.retrieval_service import (
    normalize_query,
    is_passport_related,
    is_unsupported_fee_question,
    identify_knowledge_category,
    parse_embedding,
    cosine_similarity,
)

from app.services import retrieval_service as retrieval


# ==================================================
# QUERY NORMALIZATION TESTS
# ==================================================

def test_normalize_query():
    assert normalize_query("  HELLO   WORLD!  ") == "hello world"


def test_normalize_query_removes_special_characters():
    assert normalize_query("Passport@India#2026") == "passport india 2026"


# ==================================================
# PASSPORT VALIDATION TESTS
# ==================================================

@pytest.mark.parametrize(
    "query",
    [
        "How do I apply for an Indian passport?",
        "What is Non-ECR status?",
        "Which documents prove my present address?",
        "What is the date of birth proof?",
    ],
)
def test_passport_related_queries(query):
    assert is_passport_related(query) is True


@pytest.mark.parametrize(
    "query",
    [
        "How do I renew my driving licence?",
        "How can I book a railway ticket?",
        "How do I file an income tax return?",
    ],
)
def test_unrelated_queries(query):
    assert is_passport_related(query) is False


# ==================================================
# UNSUPPORTED FEE TESTS
# ==================================================

@pytest.mark.parametrize(
    "query",
    [
        "What is the passport fee?",
        "How much does a passport cost?",
        "What are the Tatkal charges?",
    ],
)
def test_unsupported_fee_questions(query):
    assert is_unsupported_fee_question(query) is True


def test_non_fee_question():
    assert is_unsupported_fee_question(
        "What documents are required for a fresh passport?"
    ) is False


# ==================================================
# KNOWLEDGE CATEGORY TESTS
# ==================================================

@pytest.mark.parametrize(
    "query, expected",
    [
        ("What is Non-ECR eligibility?", "non-ecr"),
        ("Which documents prove my date of birth?", "dob"),
        ("What is present address proof?", "address"),
        ("What documents should I carry?", "document-checklist"),
        ("How do I apply for a fresh passport?", "application"),
        ("Tell me about cooking recipes", None),
    ],
)
def test_knowledge_category_detection(query, expected):
    assert identify_knowledge_category(query) == expected


# ==================================================
# EMBEDDING PARSER TESTS
# ==================================================

def test_parse_embedding_from_list():
    assert parse_embedding([1, 2, 3]) == [1.0, 2.0, 3.0]


def test_parse_embedding_from_tuple():
    assert parse_embedding((1, 2, 3)) == [1.0, 2.0, 3.0]


def test_parse_embedding_from_json_string():
    assert parse_embedding("[1, 2, 3]") == [1.0, 2.0, 3.0]


def test_parse_embedding_invalid_format():
    with pytest.raises(ValueError):
        parse_embedding({"embedding": [1, 2, 3]})


# ==================================================
# COSINE SIMILARITY TESTS
# ==================================================

def test_cosine_similarity_identical_vectors():
    assert cosine_similarity([1, 0], [1, 0]) == pytest.approx(1.0)


def test_cosine_similarity_orthogonal_vectors():
    assert cosine_similarity([1, 0], [0, 1]) == pytest.approx(0.0)


def test_cosine_similarity_opposite_vectors():
    assert cosine_similarity([1, 0], [-1, 0]) == pytest.approx(-1.0)


def test_cosine_similarity_zero_vector():
    assert cosine_similarity([0, 0], [1, 1]) == 0.0


def test_cosine_similarity_dimension_mismatch():
    with pytest.raises(ValueError):
        cosine_similarity([1, 2], [1, 2, 3])


# ==================================================
# MOCK DATABASE HELPERS
# ==================================================

class FakeQuery:
    """Mocks the SQLAlchemy query chain used by retrieval."""

    def __init__(self, results):
        self.results = results
        self.join_called = False
        self.filter_called = False

    def join(self, *args, **kwargs):
        self.join_called = True
        return self

    def filter(self, *args, **kwargs):
        self.filter_called = True
        return self

    def all(self):
        return self.results


def make_fake_chunk(chunk_id, embedding, content="Test content"):
    return SimpleNamespace(
        id=chunk_id,
        embedding=embedding,
        content=content,
    )


def make_fake_source(title):
    return SimpleNamespace(
        title=title,
        authority="Ministry of External Affairs",
        source_url="https://example.com",
    )


def make_fake_db(chunks):
    fake_query = FakeQuery(chunks)

    db = Mock()
    db.query.return_value = fake_query

    return db, fake_query


# ==================================================
# MAIN RETRIEVAL PIPELINE TESTS
# ==================================================

def test_retrieval_empty_query_does_not_call_embedding(monkeypatch):
    db = Mock()

    embedding_mock = Mock()

    monkeypatch.setattr(
        retrieval,
        "generate_embedding",
        embedding_mock,
    )

    assert retrieval.retrieve_relevant_chunks(db, "") == []
    assert retrieval.retrieve_relevant_chunks(db, "   ") == []

    embedding_mock.assert_not_called()
    db.query.assert_not_called()


def test_retrieval_unrelated_query_is_rejected(monkeypatch):
    db = Mock()

    embedding_mock = Mock()

    monkeypatch.setattr(
        retrieval,
        "generate_embedding",
        embedding_mock,
    )

    result = retrieval.retrieve_relevant_chunks(
        db,
        "How do I renew my driving licence?",
    )

    assert result == []

    embedding_mock.assert_not_called()
    db.query.assert_not_called()


def test_retrieval_fee_question_is_rejected(monkeypatch):
    db = Mock()

    embedding_mock = Mock()

    monkeypatch.setattr(
        retrieval,
        "generate_embedding",
        embedding_mock,
    )

    result = retrieval.retrieve_relevant_chunks(
        db,
        "What is the passport fee?",
    )

    assert result == []

    embedding_mock.assert_not_called()
    db.query.assert_not_called()


@pytest.mark.parametrize("top_k", [0, -1, -5])
def test_retrieval_invalid_top_k_returns_empty(top_k, monkeypatch):
    db = Mock()

    embedding_mock = Mock()

    monkeypatch.setattr(
        retrieval,
        "generate_embedding",
        embedding_mock,
    )

    result = retrieval.retrieve_relevant_chunks(
        db,
        "What is present address proof?",
        top_k=top_k,
    )

    assert result == []

    embedding_mock.assert_not_called()
    db.query.assert_not_called()


def test_retrieval_returns_empty_when_no_verified_chunks(monkeypatch):
    db, fake_query = make_fake_db([])

    monkeypatch.setattr(
        retrieval,
        "generate_embedding",
        lambda query: [1.0, 0.0],
    )

    result = retrieval.retrieve_relevant_chunks(
        db,
        "What is present address proof?",
    )

    assert result == []
    assert fake_query.join_called
    assert fake_query.filter_called


def test_retrieval_filters_by_category_source(monkeypatch):
    chunks = [
        (
            make_fake_chunk(1, [1.0, 0.0]),
            make_fake_source(
                "Passport Seva - Proof of Present Address"
            ),
        ),
        (
            make_fake_chunk(2, [1.0, 0.0]),
            make_fake_source(
                "Passport Seva - Non-ECR Eligibility"
            ),
        ),
    ]

    db, _ = make_fake_db(chunks)

    monkeypatch.setattr(
        retrieval,
        "generate_embedding",
        lambda query: [1.0, 0.0],
    )

    result = retrieval.retrieve_relevant_chunks(
        db,
        "What is present address proof?",
    )

    assert len(result) == 1
    assert result[0]["chunk_id"] == 1

    assert (
        "Present Address"
        in result[0]["source_title"]
    )


def test_retrieval_returns_empty_when_category_source_missing(monkeypatch):
    chunks = [
        (
            make_fake_chunk(1, [1.0, 0.0]),
            make_fake_source(
                "Passport Seva - Non-ECR Eligibility"
            ),
        ),
    ]

    db, _ = make_fake_db(chunks)

    monkeypatch.setattr(
        retrieval,
        "generate_embedding",
        lambda query: [1.0, 0.0],
    )

    result = retrieval.retrieve_relevant_chunks(
        db,
        "What is present address proof?",
    )

    assert result == []


def test_retrieval_skips_invalid_stored_embeddings(monkeypatch):
    chunks = [
        (
            make_fake_chunk(1, "invalid-json"),
            make_fake_source(
                "Passport Seva - Proof of Present Address"
            ),
        ),
        (
            make_fake_chunk(2, [1.0, 0.0]),
            make_fake_source(
                "Passport Seva - Proof of Present Address"
            ),
        ),
    ]

    db, _ = make_fake_db(chunks)

    monkeypatch.setattr(
        retrieval,
        "generate_embedding",
        lambda query: [1.0, 0.0],
    )

    result = retrieval.retrieve_relevant_chunks(
        db,
        "What is present address proof?",
    )

    assert len(result) == 1
    assert result[0]["chunk_id"] == 2


def test_retrieval_applies_similarity_threshold(monkeypatch):
    chunks = [
        (
            make_fake_chunk(1, [1.0, 0.0]),
            make_fake_source(
                "Passport Seva - Proof of Present Address"
            ),
        ),
        (
            make_fake_chunk(2, [0.0, 1.0]),
            make_fake_source(
                "Passport Seva - Proof of Present Address"
            ),
        ),
    ]

    db, _ = make_fake_db(chunks)

    monkeypatch.setattr(
        retrieval,
        "generate_embedding",
        lambda query: [1.0, 0.0],
    )

    result = retrieval.retrieve_relevant_chunks(
        db,
        "What is present address proof?",
    )

    assert len(result) == 1
    assert result[0]["chunk_id"] == 1
    assert result[0]["similarity_score"] >= 0.62


def test_retrieval_sorts_results_by_similarity(monkeypatch):
    chunks = [
        (
            make_fake_chunk(1, [0.8, 0.6]),
            make_fake_source(
                "Passport Seva - Proof of Present Address"
            ),
        ),
        (
            make_fake_chunk(2, [1.0, 0.0]),
            make_fake_source(
                "Passport Seva - Proof of Present Address"
            ),
        ),
        (
            make_fake_chunk(3, [0.9, 0.1]),
            make_fake_source(
                "Passport Seva - Proof of Present Address"
            ),
        ),
    ]

    db, _ = make_fake_db(chunks)

    monkeypatch.setattr(
        retrieval,
        "generate_embedding",
        lambda query: [1.0, 0.0],
    )

    result = retrieval.retrieve_relevant_chunks(
        db,
        "What is present address proof?",
        top_k=3,
    )

    scores = [
        item["similarity_score"]
        for item in result
    ]

    assert scores == sorted(scores, reverse=True)


def test_retrieval_respects_top_k(monkeypatch):
    chunks = [
        (
            make_fake_chunk(i, [1.0, 0.0]),
            make_fake_source(
                "Passport Seva - Proof of Present Address"
            ),
        )
        for i in range(5)
    ]

    db, _ = make_fake_db(chunks)

    monkeypatch.setattr(
        retrieval,
        "generate_embedding",
        lambda query: [1.0, 0.0],
    )

    result = retrieval.retrieve_relevant_chunks(
        db,
        "What is present address proof?",
        top_k=2,
    )

    assert len(result) == 2
