
from app.database.database import SessionLocal
from app.services.knowledge_service import ingest_knowledge

SOURCE_CONTENT = """
INDIAN PASSPORT - DOCUMENT CHECKLIST
FRESH PASSPORT - ADULT APPLICANT - NORMAL SCHEME

AUTHORITY:
Ministry of External Affairs, Government of India.
Passport Seva.

SCOPE:
This guidance covers an adult applying for a fresh Ordinary
Indian Passport under the Normal scheme, in the ordinary
case of an Indian citizen by birth.

It does not replace the official Document Advisor.
Additional documents may be required depending on the
applicant's circumstances and jurisdiction.

1. BASIC DOCUMENT CATEGORIES

According to the Passport Application Instruction Booklet,
an ordinary adult fresh passport applicant who is an Indian
citizen by birth normally needs:

- Proof of current residential address.
- Proof of date of birth.
- Documentary proof for Non-ECR status, if eligible.
- Additional documents where applicable to the case.

2. ACCEPTABLE ADDRESS PROOF

Passport Seva lists the following documents as acceptable
proof of present address:

- Water bill.
- Telephone bill (landline or post-paid mobile).
- Electricity bill.
- Income Tax Assessment Order.
- Election Commission Photo Identity Card.
- Proof of gas connection.
- Certificate from an employer of a reputed company
  on its letterhead.
- Spouse's passport copy, including the first and last
  pages with family details showing the applicant as spouse,
  provided the applicant's present address matches the
  address in the spouse's passport.
- Aadhaar Card.
- Rent Agreement.
- Photo passbook of a running bank account maintained
  with a Scheduled Public Sector Bank, Scheduled Private
  Sector Indian Bank, or Regional Rural Bank.

IMPORTANT ADDRESS RULES:

- Present address proof is required, irrespective of how
  long the applicant has lived at that address.
- The applicant must mention all places of residence
  during the previous one year in the application form.
- Address proof for previous addresses is not required
  merely because the applicant lived there during that year.

3. ACCEPTABLE DATE OF BIRTH PROOF

For applicants born before 1 October 2023, Passport Seva
lists the following acceptable documents, provided the
document contains the applicant's date of birth:

- Birth Certificate issued by an authorised Registrar
  of Births and Deaths, Municipal Corporation, or other
  empowered authority.
- Transfer, school-leaving, or matriculation certificate
  issued by the recognised school last attended or
  recognised educational board.
- Permanent Account Number (PAN) Card issued by the
  Income Tax Department.
- Extract of the applicant's government service record,
  or Pay Pension Order for retired government servants,
  duly attested or certified by the authorised officer.
- Driving licence issued by the concerned State
  Government Transport Department.
- Election Photo Identity Card issued by the Election
  Commission of India.
- Life Insurance Corporation or public company policy
  bond containing the holder's date of birth.

For applicants born on or after 1 October 2023, the
listed requirement is a Birth Certificate issued by an
authorised Registrar of Births and Deaths, Municipal
Corporation, or other empowered authority.

The applicant must check the current official DOB list
before selecting a document.

4. NON-ECR DOCUMENTATION

For an ordinary adult fresh passport application,
documentary proof of Non-ECR status is applicable if
the applicant is eligible for that category.

Eligibility depends on the applicant's circumstances
and the applicable government rules.

Examples of qualifying categories and their documentary
requirements must be checked against the official
Non-ECR guidance.

Do not assume that every applicant is eligible for
Non-ECR status.

5. ORIGINALS AND PHOTOCOPIES

Applicants should carry:

- Original supporting documents.
- One set of self-attested photocopies.

Passport Seva states that original documents are verified
at the Passport Seva Kendra and returned to the applicant.

A photograph is generally not required for an adult
applicant visiting a PSK or POPSK.

6. ADDITIONAL DOCUMENTS

Additional documents may be required in special cases,
including circumstances involving:

- Name changes or discrepancies in personal particulars.
- Adoption.
- Special citizenship categories.
- Particular differences in supporting documents.
- Other circumstances identified by the competent
  Passport Authority.

The applicant should use the official Fresh Passport
Document Advisor to identify case-specific requirements.

7. IMPORTANT PRECAUTIONS

- Aadhaar is listed as an acceptable address proof.
  Do not treat it as a standalone DOB proof based on
  the current official DOB list.
- A document must meet the conditions specified by
  Passport Seva to be accepted.
- The address proof should relate to the present address.
- The applicant must disclose previous places of residence
  during the previous one year in the application.
- Do not assume that one document satisfies every
  document category.
- The final document requirements are determined by
  Passport Seva and the competent Passport Authority.

8. OFFICIAL REFERENCES

Fresh Passport Document Advisor:
https://services1.passportindia.gov.in/psp/docAdvisor/attachmentAdvFreshInp

Acceptable Proof of Address:
https://services2.passportindia.gov.in/psp/ListDocuments

Acceptable Proof of Date of Birth:
https://www.passportindia.gov.in/psp/ListDOB

Passport Application Instruction Booklet:
https://passportindia.gov.in/AppOnlineProject/pdf/ApplicationformInstructionBooklet-V3.0.pdf

General Passport Application Guidance:
https://www.passportindia.gov.in/psp/GettingStarted

This source provides general document guidance.
Applicants must consult the official Passport Seva
Document Advisor for their individual circumstances.
"""


def main():
    db = SessionLocal()

    try:
        result = ingest_knowledge(
            db=db,
            title="Passport Seva - Fresh Passport Documents for Adults",
            authority="Ministry of External Affairs, Government of India",
            source_url=(
                "https://services1.passportindia.gov.in/"
                "psp/docAdvisor/attachmentAdvFreshInp"
            ),
            content=SOURCE_CONTENT,
            is_verified=True,
        )

        print("Fresh passport document knowledge ingestion successful!")
        print(result)

    except Exception as error:
        print("Knowledge ingestion failed:", error)
        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()
