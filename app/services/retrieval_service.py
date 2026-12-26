
import math
import json
import re

from sqlalchemy.orm import Session

from app.database.models import KnowledgeSource, KnowledgeChunk
from app.services.embedding_service import generate_embedding


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

DEFAULT_SIMILARITY_THRESHOLD = 0.70

CATEGORY_SIMILARITY_THRESHOLDS = {
    "address": 0.62,
    "dob": 0.62,
    "non-ecr": 0.62,
    "application": 0.62,
}


# --------------------------------------------------
# PASSPORT DOMAIN VALIDATION
# --------------------------------------------------

PASSPORT_KEYWORDS = {
    "passport",
    "passport seva",
    "passport application",
    "passport renewal",
    "passport reissue",
    "passport office",
    "passport kendra",
    "passport appointment",
    "fresh passport",
    "non-ecr",
    "non ecr",
    "ecr",
    "emigration check",
    "annexure",
    "identity certificate",
    "present address",
    "address proof",
    "proof of address",
    "date of birth",
    "birth certificate",
    "diplomatic passport",
    "official passport",
}

PASSPORT_INTENT_PHRASES = {
    "prove where i live",
    "proof of where i live",
    "where i live",
    "proof of residence",
    "residential address",
    "birth date",
    "date i was born",
    "when i was born",
    "my date of birth",
    "establish my birth date",
}

UNRELATED_KEYWORDS = {
    "driving licence",
    "driving license",
    "vehicle registration",
    "income tax return filing",
    "railway ticket",
    "train reservation",
    "voter id",
    "electricity bill payment",
}


# --------------------------------------------------
# QUERY NORMALIZATION
# --------------------------------------------------

def normalize_query(query: str) -> str:
    query = query.lower().strip()
    query = re.sub(r"[^a-z0-9\s-]", " ", query)
    query = re.sub(r"\s+", " ", query)
    return query


# --------------------------------------------------
# PASSPORT QUESTION CHECK
# --------------------------------------------------

def is_passport_related(query: str) -> bool:
    query = normalize_query(query)

    if any(term in query for term in UNRELATED_KEYWORDS):
        return False

    if any(term in query for term in PASSPORT_KEYWORDS):
        return True

    if any(term in query for term in PASSPORT_INTENT_PHRASES):
        return True

    return False


# --------------------------------------------------
# KNOWLEDGE CATEGORY DETECTION
# --------------------------------------------------

def identify_knowledge_category(query: str):

    query = normalize_query(query)

    non_ecr_terms = {
        "non-ecr",
        "non ecr",
        "ecr",
        "emigration check",
        "diplomatic passport",
        "official passport",
        "eligible for non",
        "non-ecr eligibility",
    }

    if any(term in query for term in non_ecr_terms):
        return "non-ecr"

    dob_terms = {
        "date of birth",
        "birth date",
        "birth certificate",
        "date i was born",
        "when i was born",
        "my date of birth",
        "birth proof",
        "birth records",
    }

    if any(term in query for term in dob_terms):
        return "dob"

    address_terms = {
        "present address",
        "address proof",
        "proof of address",
        "proof of residence",
        "residential address",
        "where i live",
        "prove where i live",
        "current address",
    }

    if any(term in query for term in address_terms):
        return "address"

    document_checklist_terms = {
        "what documents",
        "which documents",
        "documents required",
        "required documents",
        "documents needed",
        "documents should i carry",
        "papers required",
        "papers needed",
        "document checklist",
        "passport checklist",
        "document requirements",
        "supporting documents",
        "what all documents",
    }

    if any(term in query for term in document_checklist_terms):
        return "document-checklist"

    application_terms = {
        "fresh passport",
        "fresh indian passport",
        "apply for a fresh",
        "apply for fresh",
        "new passport",
        "first passport",
        "first time passport",
        "passport application",
        "apply for passport",
        "applying for passport",
        "passport reissue",
        "reissue of passport",
        "reissue my passport",
        "passport renewal",
        "renew my passport",
        "renewal of passport",
        "passport appointment",
        "appointment for passport",
        "passport seva kendra",
        "passport seva",
        "psk",
        "popsk",
        "pops k",
        "application reference number",
        "arn",
        "book an appointment",
        "book appointment",
    }

    if any(term in query for term in application_terms):
        return "application"

    return None


# --------------------------------------------------
# EMBEDDING PARSER
# --------------------------------------------------

def parse_embedding(embedding):

    if isinstance(embedding, (list, tuple)):
        return [float(value) for value in embedding]

    if isinstance(embedding, str):
        parsed = json.loads(embedding)

        if isinstance(parsed, list):
            return [float(value) for value in parsed]

    raise ValueError("Unsupported embedding format.")


# --------------------------------------------------
# COSINE SIMILARITY
# --------------------------------------------------

def cosine_similarity(vector_a, vector_b):

    if len(vector_a) != len(vector_b):
        raise ValueError("Embedding dimensions do not match.")

    dot_product = sum(
        a * b for a, b in zip(vector_a, vector_b)
    )

    magnitude_a = math.sqrt(
        sum(a * a for a in vector_a)
    )

    magnitude_b = math.sqrt(
        sum(b * b for b in vector_b)
    )

    if magnitude_a == 0 or magnitude_b == 0:
        return 0.0

    return dot_product / (magnitude_a * magnitude_b)


# --------------------------------------------------
# MAIN RETRIEVAL FUNCTION
# --------------------------------------------------

def retrieve_relevant_chunks(
    db: Session,
    query: str,
    top_k: int = 3
) -> list:

    if not query or not query.strip():
        return []

    if top_k <= 0:
        return []

    # Step 1: Validate passport-related question.
    if not is_passport_related(query):
        print("DEBUG: Question rejected - outside passport scope.")
        return []

    # Step 2: Detect knowledge category.
    category = identify_knowledge_category(query)

    similarity_threshold = CATEGORY_SIMILARITY_THRESHOLDS.get(
        category,
        DEFAULT_SIMILARITY_THRESHOLD
    )

    print(f"\nDEBUG: Detected category: {category}")
    print(f"DEBUG: Similarity threshold: {similarity_threshold}")

    # Step 3: Generate query embedding.
    query_embedding = generate_embedding(query)

    # Step 4: Fetch verified knowledge chunks.
    knowledge_chunks = (
        db.query(KnowledgeChunk, KnowledgeSource)
        .join(
            KnowledgeSource,
            KnowledgeChunk.source_id == KnowledgeSource.id
        )
        .filter(KnowledgeSource.is_verified == 1)
        .all()
    )

    # Step 5: Select the appropriate knowledge sources.
    category_source_terms = {
        "address": [
            "proof of present address",
        ],
        "dob": [
            "proof of date of birth",
        ],
        "non-ecr": [
            "non-ecr eligibility",
        ],
        "document-checklist": [
            "fresh passport documents for adults",
        ],
        "application": [
            "fresh application and reissue process",
            "fresh passport documents for adults",
        ],
    }

    source_terms = category_source_terms.get(category, [])

    if source_terms:

        filtered_chunks = [
            (chunk, source)
            for chunk, source in knowledge_chunks
            if any(
                term in source.title.lower()
                for term in source_terms
            )
        ]

        if filtered_chunks:
            knowledge_chunks = filtered_chunks

    print(
        f"DEBUG: Knowledge chunks considered: "
        f"{len(knowledge_chunks)}"
    )

    # Step 6: Calculate similarity scores.
    results = []

    for chunk, source in knowledge_chunks:

        try:
            stored_embedding = parse_embedding(chunk.embedding)

            score = cosine_similarity(
                query_embedding,
                stored_embedding
            )

            results.append({
                "chunk_id": chunk.id,
                "content": chunk.content,
                "similarity_score": round(score, 4),
                "source_title": source.title,
                "authority": source.authority,
                "source_url": source.source_url,
            })

        except (ValueError, TypeError, json.JSONDecodeError) as error:
            print(
                f"DEBUG: Skipping invalid embedding "
                f"for chunk {chunk.id}: {error}"
            )
            continue

    # Step 7: Sort by similarity.
    results.sort(
        key=lambda item: item["similarity_score"],
        reverse=True
    )

    print("\nDEBUG - Raw similarity scores:")

    for result in results[:5]:
        print(
            f"{result['source_title']} | "
            f"Score: {result['similarity_score']}"
        )

    # Step 8: Apply similarity threshold.
    relevant_results = [
        result for result in results
        if result["similarity_score"] >= similarity_threshold
    ]

    print(
        f"DEBUG: Chunks above threshold "
        f"({similarity_threshold}): "
        f"{len(relevant_results)}"
    )

    # Step 9: Return top matching chunks.
    return relevant_results[:top_k]
