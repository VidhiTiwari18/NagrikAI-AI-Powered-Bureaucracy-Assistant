
from app.database.database import SessionLocal
from app.services.knowledge_service import ingest_knowledge

SOURCE_CONTENT = """
INDIAN PASSPORT - FRESH APPLICATION AND REISSUE PROCESS

AUTHORITY:
Ministry of External Affairs, Government of India.
Passport Seva.

1. FRESH PASSPORT APPLICATION

An applicant can apply for a Fresh Passport if they are
applying for an Ordinary Passport for the first time.

An applicant who has never held an Ordinary Passport should
select the Fresh Passport category.

2. REISSUE OF PASSPORT

An applicant should apply for Reissue of Passport when
requesting another passport in place of an existing passport.

Common reasons for reissue include:

- Change in existing personal particulars.
- Passport validity expired within the specified period
  or is due to expire.
- Passport validity expired more than three years ago.
- Exhaustion of passport pages.
- Damaged passport.
- Lost passport.

The applicant must select the appropriate reason and follow
the applicable document requirements.

3. ONLINE APPLICATION PROCESS

The general online application process is:

Step 1:
Register as a user on the official Passport Seva portal.

Step 2:
Log in using the registered Login ID and password.

Step 3:
Open the Services section and select
Apply for Fresh Passport/Re-issue of Passport.

Step 4:
Select the appropriate Passport Office based on the
applicant's current place of residence.

Step 5:
Complete the application form with the required details,
including applicant, family, address and other particulars.

Step 6:
Review the application carefully before submission.

Step 7:
Submit the application and obtain the Application
Reference Number (ARN).

4. PAYMENT AND APPOINTMENT

After submitting the application:

- Open the submitted application from the applicant dashboard.
- Select the Pay and Schedule Appointment option.
- Pay the applicable passport service fee.
- Select the appointment quota available for the application.
- Choose a Passport Seva Kendra (PSK) or
  Post Office Passport Seva Kendra (POPSK).
- Select an available appointment.
- Complete the booking and retain the confirmation.

Online payment is mandatory for appointment booking
at Passport Seva Kendras and Post Office Passport
Seva Kendras, subject to the applicable service rules.

5. VISIT TO PASSPORT SEVA KENDRA

The applicant should visit the selected PSK or POPSK
on the scheduled appointment date.

The applicant should carry the required original documents
and applicable self-attested photocopies.

Passport Seva officials verify the submitted documents
and process the application according to applicable rules.

6. IMPORTANT PRECAUTIONS

- Carefully check all personal information before submitting.
- Changes cannot normally be made to the application
  after submission.
- The applicant must select the correct service category.
- Additional documents may be requested by the
  competent Passport Authority.
- Submission of an application does not guarantee
  passport issuance.
- Final processing and issuance are subject to official
  verification and applicable government rules.

7. OFFICIAL REFERENCES

Fresh and reissue application process:
https://www.passportindia.gov.in/psp/Apply

Application form FAQs:
https://www.passportindia.gov.in/psp/FaqApplicationForm

General passport application guidance:
https://www.passportindia.gov.in/psp/GettingStarted

Document requirements for reissue:
https://services2.passportindia.gov.in/psp/docAdvisor/reissuePassport

This knowledge source provides general procedural guidance.
Applicants must consult the official Passport Seva portal
for current instructions and case-specific requirements.
"""


def main():
    db = SessionLocal()

    try:
        result = ingest_knowledge(
            db=db,
            title="Passport Seva - Fresh Application and Reissue Process",
            authority="Ministry of External Affairs, Government of India",
            source_url="https://www.passportindia.gov.in/psp/Apply",
            content=SOURCE_CONTENT,
            is_verified=True,
        )

        print("Passport application knowledge ingestion successful!")
        print(result)

    except Exception as error:
        print("Knowledge ingestion failed:", error)
        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()
