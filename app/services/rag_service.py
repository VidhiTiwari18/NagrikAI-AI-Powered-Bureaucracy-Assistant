
from sqlalchemy.orm import Session

from app.core.gemini_client import client
from app.services.retrieval_service import retrieve_relevant_chunks


GENERATION_MODEL = "gemini-3.5-flash-lite"


def ask_passport_question(db: Session, question: str) -> dict:

    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    # Step 1: Retrieve relevant knowledge
    retrieved_chunks = retrieve_relevant_chunks(
        db=db,
        query=question,
        top_k=3
    )

    if not retrieved_chunks:
        return {
            "answer": (
                "I could not find sufficient verified information "
                "in the current passport knowledge base. "
                "Please check the official Passport Seva website."
            ),
            "sources": []
        }

    # Step 2: Prepare context
    context = "\n\n".join(
        [
            f"Source: {item['source_title']}\n"
            f"Authority: {item['authority']}\n"
            f"Information: {item['content']}"
            for item in retrieved_chunks
        ]
    )

    # Step 3: Ask Gemini to answer only from retrieved context
    prompt = f"""
You are NagrikAI, an Indian government document assistance
system.

Answer the user's question using ONLY the provided context.

STRICT RULES:
1. Do not invent government rules or requirements.
2. Do not use information outside the provided context.
3. If the context does not contain sufficient information,
   clearly say that you do not have enough verified information.
4. Use simple, understandable English.
5. Do not claim to approve or reject any passport application.
6. Recommend checking Passport Seva for final confirmation.

VERIFIED KNOWLEDGE CONTEXT:
{context}

USER QUESTION:
{question}

Provide a clear and helpful answer.
"""

    response = client.models.generate_content(
        model=GENERATION_MODEL,
        contents=prompt
    )

    answer = response.text or (
        "I could not generate an answer. Please check the "
        "official Passport Seva website."
    )

    # Step 4: Return answer and source references
    sources = [
        {
            "title": item["source_title"],
            "authority": item["authority"],
            "url": item["source_url"],
            "similarity_score": item["similarity_score"]
        }
        for item in retrieved_chunks
    ]

    return {
        "answer": answer.strip(),
        "sources": sources
    }
