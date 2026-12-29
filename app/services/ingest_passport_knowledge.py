
from app.database.database import SessionLocal
from app.services.knowledge_service import ingest_knowledge

SOURCE_CONTENT = """
INDIAN PASSPORT - PROOF OF PRESENT ADDRESS

According to the official Passport Seva website, the following
documents are accepted as proof of present address:

1. Water Bill.
2. Telephone bill (landline or postpaid mobile).
3. Electricity Bill.
4. Income Tax Assessment Order.
5. Election Commission Photo ID Card.
6. Proof of Gas Connection.
7. Employer certificate from eligible reputed companies.
   Only public limited companies can issue this on company
   letterhead with a seal. Computerised printouts are not accepted.
8. Spouse's passport copy, including first and last pages and
   family details mentioning the applicant as spouse. The
   applicant's present address must match the passport address.
9. Parent's passport copy for minor applicants.
10. Aadhaar Card or e-Aadhaar. Acceptance is subject to
    successful validation with the Aadhaar database.
11. Rent Agreement.
12. Photo passbook of a running bank account from eligible
    Scheduled Public Sector Banks, Scheduled Private Sector
    Indian Banks, or Regional Rural Banks.

IMPORTANT CONDITIONS:

- Proof is required for the applicant's present address only,
  regardless of how long the applicant has lived there.
- The applicant must still mention all places of residence
  during the previous one year in the passport application form.
- Aadhaar acceptance as proof of address and photo identity
  is subject to successful validation.
- Final document verification is performed by Passport Seva
  officials.
"""


def main():
    db = SessionLocal()

    try:
        result = ingest_knowledge(
            db=db,
            title="Passport Seva - Proof of Present Address",
            authority="Ministry of External Affairs, Government of India",
            source_url="https://www.passportindia.gov.in/psp/ListDocuments",
            content=SOURCE_CONTENT,
            is_verified=True,
        )

        print("Knowledge ingestion successful!")
        print(result)

    except Exception as error:
        print("Knowledge ingestion failed:", error)
        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()
