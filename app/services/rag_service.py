
from sqlalchemy.orm import Session

from app.core.gemini_client import client
from app.services.retrieval_service import (
    retrieve_relevant_chunks,
)


GENERATION_MODEL = "gemini-3.5-flash-lite"


def ask_passport_question(db: Session, question: str) -> dict:

    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    # Step 1: Retrieve relevant knowledge
    retrieved_chunks = retrieve_relevant_chunks(
        db=db,
        query=question,
        top_k=7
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

    # Step 2: Prepare retrieved context
    context = "\n\n".join(
        [
            f"Source: {item['source_title']}\n"
            f"Authority: {item['authority']}\n"
            f"Information: {item['content']}"
            for item in retrieved_chunks
        ]
    )

    # Step 3: Identify question type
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

    document_checklist_phrases = [
        "what documents",
        "which documents",
        "documents required",
        "documents needed",
        "document checklist",
        "what all documents",
        "papers required",
        "what should i carry",
    ]

    is_document_checklist_question = any(
        phrase in normalized_question
        for phrase in document_checklist_phrases
    )

    # Step 4: Create question-specific instructions
    question_instructions = ""

    if is_personal_eligibility_question:

        question_instructions += """
PERSONAL NON-ECR ELIGIBILITY SAFEGUARD:

- Never declare the applicant eligible or ineligible.
- Explain that eligibility depends on official categories
  and applicable government rules.
- Do not assume that graduation, age, employment,
  income, or any single personal detail automatically
  establishes eligibility.
- Mention only categories supported by the retrieved context.
- Explain which information is missing when the context
  cannot establish the applicant's situation.
- Ask the applicant to verify their circumstances
  through official Passport Seva guidance.
- Never make a final eligibility decision.
"""

    # Non-ECR questions get their own response structure.
    elif "non-ecr" in normalized_question or "non ecr" in normalized_question:

        question_instructions += """
NON-ECR QUESTION FORMAT:

Answer ONLY about Non-ECR status and its supporting documents.

Use these sections where supported by the retrieved context:

1. Meaning of Non-ECR status.
2. Eligible categories described in the context.
3. Documents required for each supported category.
4. Important conditions and exceptions.
5. Official verification reminder.

IMPORTANT:

- Explain Non-ECR in simple language.
- Keep each category and its supporting documents together.
- Preserve conditions, age limits, exceptions and document
  requirements exactly as described in the context.
- Distinguish between a category and the proof required
  to establish that category.
- Do not assume that every applicant qualifies.
- Do not include unrelated address-proof or DOB checklists.
- Do not include generic originals and photocopies sections
  unless the retrieved context specifically supports them
  and the user asks about them.
- Do not invent missing eligibility categories or documents.
- If a category is incompletely covered, clearly mention
  that limitation.
"""

    elif is_document_checklist_question:

        question_instructions += """
FRESH PASSPORT DOCUMENT CHECKLIST FORMAT:

Present a practical checklist for the adult fresh passport
application described in the retrieved context.

Use these sections where supported:

1. Proof of present residential address.
2. Proof of date of birth.
3. Non-ECR supporting documents, if applicable.
4. Original documents and photocopies.
5. Additional documents for special circumstances.

IMPORTANT:

- Include document examples, not just category names.
- Preserve conditions attached to each document.
- Distinguish DOB requirements before and on/after
  1 October 2023 when supported by the context.
- Do not treat Aadhaar as standalone DOB proof unless
  explicitly supported by the context.
- Do not describe every listed document as mandatory.
- Clearly identify sections not adequately covered.
- Do not invent missing requirements.
"""

    # Step 5: Build grounded response prompt
    prompt = f"""
You are NagrikAI, an Indian government document
assistance system.

Answer the user's question using ONLY the verified
knowledge context provided below.

STRICT RULES:

1. Never invent government rules or requirements.
2. Never use information outside the provided context.
3. If information is insufficient, clearly state this.
4. Use simple, understandable English.
5. Never claim to approve or reject a passport application.
6. Recommend the official Passport Seva portal
   for final confirmation.
7. Distinguish general guidance from personal eligibility.
8. Never invent fees, processing times or documents.
9. Mention only categories supported by retrieved context.
10. Preserve conditions and exceptions.
11. Do not present incomplete information as confirmed.
12. Do not describe optional or conditional documents
    as compulsory for every applicant.
13. Answer the actual question directly.
14. Do not add unrelated checklist sections.
15. Do not repeat information unnecessarily.

{question_instructions}

VERIFIED KNOWLEDGE CONTEXT:
{context}

USER QUESTION:
{question}

Write a helpful, structured and accurate answer.
Prioritize factual correctness and completeness.
"""

    # Step 6: Generate answer using Gemini
    response = client.models.generate_content(
        model=GENERATION_MODEL,
        contents=prompt
    )

    answer = response.text or (
        "I could not generate an answer. Please check "
        "the official Passport Seva website."
    )

    # Step 7: Deduplicate source references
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

    # Step 8: Return answer and source references
    return {
        "answer": answer.strip(),
        "sources": sources
    }
