
from app.database.database import SessionLocal
from app.services.knowledge_service import ingest_knowledge

SOURCE_CONTENT = """
INDIAN PASSPORT - PROOF OF DATE OF BIRTH

According to the official Passport Seva guidelines, acceptable
proof of date of birth depends on the applicant's date of birth.

A. PERSONS BORN BEFORE 1 OCTOBER 2023

Submit any ONE of the following documents:

1. Birth certificate issued by the Registrar of Births and
   Deaths, Municipal Corporation, or another authority
   empowered under the Registration of Births and Deaths Act, 1969.

2. Transfer certificate, school leaving certificate, or
   matriculation certificate issued by the recognised school
   last attended or a recognised educational board, containing
   the applicant's date of birth.

3. Permanent Account Number (PAN) Card issued by the
   Income-tax Department, containing the applicant's date of birth.

4. Extract of the applicant's service record (for government
   servants only), or Pay Pension Order (for retired government
   servants), duly attested or certified by the officer-in-charge
   of the concerned Ministry or Department, containing the
   applicant's date of birth.

5. Driving licence issued by the Transport Department of the
   concerned State Government, containing the applicant's
   date of birth.

6. Election Photo Identity Card issued by the Election
   Commission of India, containing the applicant's date of birth.

7. Policy bond issued by the Life Insurance Corporation of
   India or public companies, containing the policy holder's
   date of birth.

IMPORTANT CONDITION:

Documents listed at points 3 to 6 above are acceptable as
proof of date of birth only when they contain the precise
date of birth of the applicant.

B. PERSONS BORN ON OR AFTER 1 OCTOBER 2023

A birth certificate is required.

It must be issued by the Registrar of Births and Deaths,
Municipal Corporation, or another authority empowered under
the Registration of Births and Deaths Act, 1969.

IMPORTANT GUIDANCE:

- The date of birth determines which document requirements apply.
- Applicants must ensure that the document contains the
  required date-of-birth information.
- Final document verification is performed by Passport
  Seva officials.
- This information is guidance and not an official approval
  or rejection of a passport application.
"""


def main():
    db = SessionLocal()

    try:
        result = ingest_knowledge(
            db=db,
            title="Passport Seva - Proof of Date of Birth",
            authority="Ministry of External Affairs, Government of India",
            source_url="https://services1.passportindia.gov.in/psp/ListDOB",
            content=SOURCE_CONTENT,
            is_verified=True,
        )

        print("DOB knowledge ingestion successful!")
        print(result)

    except Exception as error:
        print("DOB knowledge ingestion failed:", error)
        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()
