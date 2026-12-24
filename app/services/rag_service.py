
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

    # Step 2: Prepare context for Gemini
    context = "\n\n".join(
        [
            f"Source: {item['source_title']}\n"
            f"Authority: {item['authority']}\n"
            f"Information: {item['content']}"
            for item in retrieved_chunks
        ]
    )

    # Step 3: Identify personal eligibility questions
    normalized_question = question.lower()

    personal_eligibility_phrases = [
        "am i eligible",
        "do i qualify",
        "can i get non-ecr",
        "do i qualify for non-ecr",
        "am i entitled to non-ecr",
        "will i get non-ecr",
    ]

    is_personal_eligibility_question = any(
        phrase in normalized_question
        for phrase in personal_eligibility_phrases
    )

    eligibility_instruction = ""

    if is_personal_eligibility_question:
        eligibility_instruction = """
SPECIAL INSTRUCTIONS FOR PERSONAL ELIGIBILITY:

- Never decide whether the applicant is eligible.
- Explain that eligibility depends on the applicant's
  circumstances and supporting documents.
- Ask which category applies to the applicant.
- Only mention categories when the retrieved context
  contains sufficient supporting details.
- Do not mention categories whose eligibility conditions
  are incomplete or unclear.
- Never fill missing details using assumptions.
- Do not give a final eligibility decision.
"""

    # Step 4: Build grounded response prompt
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
7. Clearly distinguish between general guidance and
   applicant-specific eligibility.
8. Do not invent fees, processing times, or document requirements.
9. Only mention eligibility categories when the retrieved
   context provides sufficient supporting details.
10. If information about a category is incomplete, explicitly
    say that the knowledge base does not contain enough details.
    Never fill missing eligibility conditions using assumptions.
11. Do not present incomplete information as a confirmed
    government eligibility rule.

{eligibility_instruction}

VERIFIED KNOWLEDGE CONTEXT:
{context}

USER QUESTION:
{question}

Provide a clear, structured and helpful answer.
"""

    # Step 5: Generate answer using Gemini
    response = client.models.generate_content(
        model=GENERATION_MODEL,
        contents=prompt
    )

    answer = response.text or (
        "I could not generate an answer. Please check the "
        "official Passport Seva website."
    )

    # Step 6: Deduplicate source references
    unique_sources = {}

    for item in retrieved_chunks:

        source_url = item["source_url"]

        if source_url not in unique_sources:

            unique_sources[source_url] = {
                "title": item["source_title"],
                "authority": item["authority"],
                "url": source_url,
                "similarity_score": item["similarity_score"],
                "chunks_retrieved": 1
            }

        else:

            unique_sources[source_url]["chunks_retrieved"] += 1

            unique_sources[source_url]["similarity_score"] = max(
                unique_sources[source_url]["similarity_score"],
                item["similarity_score"]
            )

    sources = list(unique_sources.values())

    # Step 7: Return answer and unique source references
    return {
        "answer": answer.strip(),
        "sources": sources
    }
