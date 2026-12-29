
from app.database.database import SessionLocal
from app.services.knowledge_service import replace_knowledge_source

SOURCE_CONTENT = """
INDIAN PASSPORT - NON-ECR ELIGIBILITY AND SUPPORTING DOCUMENTS

Non-ECR means Non-Emigration Check Required.
An applicant must belong to an eligible category and provide
the prescribed documentary proof.

1. DIPLOMATIC AND OFFICIAL PASSPORT HOLDERS

All holders of Diplomatic or Official Passports are eligible
for Non-ECR status.

Passport Seva specifies that no separate document is required
under this category except the Diplomatic Passport itself.

2. GAZETTED GOVERNMENT SERVANTS

Eligible persons:
- All Gazetted Government servants.
- Their spouses.
- Their dependent children.

For Gazetted Government servants, acceptable documents include:
- Identity Certificate as per Annexure A.
OR
- No Objection Certificate as per Annexure G.
OR
- Prior Intimation Letter as per Annexure H.

For spouses:
- Identity Certificate as per Annexure A.
OR
- Attested marriage certificate issued by the Marriage Registrar.

For dependent children:
- Identity Certificate as per Annexure A.
OR
- Birth certificate issued by an authorised authority.
OR
- School leaving certificate, secondary school leaving
  certificate, or certificate from a recognised board.
OR
- Passport copy of the government servant.

3. EDUCATIONAL QUALIFICATION

All persons having passed matriculation (Class 10) or a
higher educational qualification are eligible.

Required document:
- Matriculation or higher educational pass certificate.

4. PERSONS ABOVE 50 YEARS OF AGE

Applicants above 50 years of age are eligible.

Acceptable documents:
- Birth certificate issued by the Municipal Authority
  or an authorised Registrar of Births and Deaths.
OR
- School leaving certificate.
OR
- Secondary school leaving certificate.
OR
- Certificate from a recognised educational board or
  recognised educational institution.

5. CHILDREN UP TO 18 YEARS OF AGE

Children up to 18 years of age are eligible for Non-ECR
under the applicable minor passport conditions.

Required document:
- Birth certificate issued by the Municipal Authority
  or an authorised Registrar of Births and Deaths.

IMPORTANT RULE FOR MINORS:

- Children up to 18 years applying for a short-validity
  passport may qualify for Non-ECR under the applicable
  minor category.
- Children between 15 and 18 years who apply for a
  full-validity passport of 10 years must provide documents
  proving their Non-ECR eligibility.
- Otherwise, ECR stamping may apply.
- For passport reissue after attaining 18 years, the
  applicant must submit documents proving Non-ECR
  eligibility; otherwise, ECR stamping will be done.

6. INCOME-TAX PAYERS

Eligible persons:
- Income-tax payers, including agricultural income-tax payers,
  in their individual capacity.
- Their spouses.
- Their dependent children below 18 years of age.

For the income-tax payer, acceptable documents include:

Option 1:
- Proof of income-tax assessment and actual payment of
  income tax for the last one year.

OR

Option 2:
- Income-tax return statement for the last one year,
  showing income tax paid by the applicant.
- The statement must be stamped by income-tax authorities.
- A copy of the PAN Card must also be provided.

IMPORTANT CONDITIONS:
- Payment of advance tax alone is not sufficient.
- Applicants submitting NIL income-tax return statements
  are not eligible under this category.

For the spouse:
- Attested marriage certificate issued by the Marriage Registrar.
- The spouse's name must be endorsed in the applicant's
  passport for verification.

For dependent children:
- Birth certificate issued by an authorised authority.
OR
- School leaving certificate or certificate from a
  recognised educational board.

7. DIPLOMA HOLDERS

Eligible persons include:
- Persons possessing a two-year diploma from an institute
  recognised by NCVT or SCVT.
- Persons holding a three-year diploma or equivalent degree
  from a polytechnic recognised by the Central or State
  Government of India.

Required document:
- Pass certificate issued by the institute.

8. NURSES

Nurses possessing qualifications recognised under the
Indian Nursing Council Act, 1947, are eligible.

Required document:
- Nursing certificate.

9. PROFESSIONAL DEGREE HOLDERS

Eligible professional degree holders include:
- Doctors holding MBBS or equivalent recognised degrees.
- Engineers.
- Chartered Accountants.
- Cost Accountants.
- Accredited Journalists.
- Lecturers and Teachers.
- Scientists.
- Advocates.

Required document:
- Certificate of the professional degree held.

Their spouses and dependent children may also qualify
subject to the applicable relationship documents.

For spouses:
- Attested marriage certificate issued by the Marriage Registrar.
- The spouse's name must meet the passport endorsement
  requirement specified by Passport Seva.

10. PERSONS WHO HAVE STAYED ABROAD FOR MORE THAN THREE YEARS

Persons who have stayed abroad for more than three years,
continuously or in separate periods, may qualify.

The total time spent outside India must exceed 1095 days.

Required supporting information includes:
- Passport copies showing relevant exit and entry stamps.
- Dates of exit and entry into India.
- Port of exit.
- Passport page number containing the relevant stamp.
- Number of days spent outside India.

Their spouses may also qualify subject to the applicable
relationship requirements.

11. SEAMEN AND SEA CADETS

Eligible applicants include:

- Seamen in possession of a Continuous Discharge
  Certificate (CDC).

Certain Sea Cadets and Deck Cadets may also qualify if:

- They have passed the final examination of the three-year
  B.Sc. Nautical Sciences course at T.S. Chanakya, Mumbai.
- They have completed three months of pre-sea training
  at a Government-approved training institute.
- They produce the identity card issued by the Shipping
  Master at Mumbai, Kolkata or Chennai, as applicable.

Required document:
- Continuous Discharge Certificate for eligible seamen.
- Applicable training and identity documents for qualifying
  Sea Cadets and Deck Cadets.

12. PERMANENT IMMIGRATION VISA HOLDERS

Persons holding a Permanent Immigration Visa or permanent
resident status in countries such as the UK, USA and Australia
may qualify.

Required documents:
- Copy of the Immigration Visa.
OR
- Permanent Resident Card of the country of stay.

IMPORTANT GUIDANCE:

- Eligibility depends on the applicant's category and
  prescribed supporting documents.
- Different categories have different documentary requirements.
- Family members must provide the relationship evidence
  specified by Passport Seva.
- Being a professional, government employee or taxpayer
  alone should not be treated as automatic proof of eligibility.
- Final document verification is performed by Passport
  Seva officials.
- NagrikAI provides guidance and does not approve or reject
  passport applications.
- Applicants should consult the official Passport Seva
  Document Advisor for their individual circumstances.
"""


def main():
    db = SessionLocal()

    try:
        result = replace_knowledge_source(
            db=db,
            title="Passport Seva - Non-ECR Eligibility and Documents",
            authority="Ministry of External Affairs, Government of India",
            source_url=(
                "https://services2.passportindia.gov.in/"
                "psp/onlineHtml/NonEcrDocuments"
            ),
            content=SOURCE_CONTENT,
            is_verified=True,
        )

        print("Non-ECR knowledge update successful!")
        print(result)

    except Exception as error:
        print("Non-ECR knowledge update failed:", error)
        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()
