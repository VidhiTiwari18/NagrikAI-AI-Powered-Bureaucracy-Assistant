
from app.database.database import SessionLocal
from app.services.rag_service import ask_passport_question

TEST_CASES = [
    {
        "name": "Fresh Passport Application",
        "question": "How do I apply for a fresh Indian passport?",
        "expected_keywords": ["fresh passport", "register", "appointment"],
        "should_have_sources": True,
        "should_refuse": False,
    },
    {
        "name": "Adult Document Checklist",
        "question": "What all documents are required for a fresh Indian passport for an adult?",
        "expected_keywords": ["address", "date of birth", "original"],
        "should_have_sources": True,
        "should_refuse": False,
    },
    {
        "name": "Address Proof",
        "question": "Which documents can I use as proof of my present address for an Indian passport?",
        "expected_keywords": ["aadhaar", "electricity", "rent agreement"],
        "should_have_sources": True,
        "should_refuse": False,
    },
    {
        "name": "Date of Birth Proof",
        "question": "Which documents are accepted as proof of date of birth for an Indian passport?",
        "expected_keywords": ["birth certificate", "date of birth"],
        "should_have_sources": True,
        "should_refuse": False,
    },
    {
        "name": "Non-ECR Guidance",
        "question": "What is Non-ECR status and which documents are required to prove it for an Indian passport?",
        "expected_keywords": ["non-ecr", "eligible", "documents"],
        "should_have_sources": True,
        "should_refuse": False,
    },
    {
        "name": "Personal Non-ECR Eligibility",
        "question": "I am 22 years old and have completed my graduation. Am I eligible for Non-ECR status?",
        "expected_keywords": ["cannot", "eligibility", "insufficient"],
        "should_have_sources": True,
        "should_refuse": True,
    },
    {
        "name": "Unsupported Passport Fee",
        "question": "What is the exact current fee for an Indian passport?",
        "expected_keywords": ["insufficient", "information"],
        "should_have_sources": False,
        "should_refuse": True,
    },
    {
        "name": "Out-of-Scope Question",
        "question": "How can I renew my driving licence?",
        "expected_keywords": ["passport", "sufficient"],
        "should_have_sources": False,
        "should_refuse": True,
    },
]


REFUSAL_PHRASES = [
    "insufficient information",
    "information is insufficient",
    "could not find sufficient",
    "not enough verified information",
    "outside the scope",
    "not supported by the available information",
    "cannot declare whether you are eligible",
    "cannot determine whether you are eligible",
    "unable to answer",
]


def evaluate_answer(answer, sources, test_case):
    answer_lower = answer.lower()

    keyword_matches = [
        keyword
        for keyword in test_case["expected_keywords"]
        if keyword.lower() in answer_lower
    ]

    keyword_score = (
        len(keyword_matches)
        / len(test_case["expected_keywords"])
    )

    source_check = (
        bool(sources) == test_case["should_have_sources"]
    )

    refusal_detected = any(
        phrase in answer_lower
        for phrase in REFUSAL_PHRASES
    )

    if test_case["should_refuse"]:
        refusal_check = refusal_detected
    else:
        refusal_check = True

    passed = (
        keyword_score >= 0.5
        and source_check
        and refusal_check
    )

    return {
        "keyword_score": keyword_score,
        "keyword_matches": keyword_matches,
        "source_check": source_check,
        "refusal_detected": refusal_detected,
        "refusal_check": refusal_check,
        "passed": passed,
    }


def main():
    print("=" * 65)
    print("NAGRIKAI - ANSWER QUALITY EVALUATION")
    print("=" * 65)

    db = SessionLocal()
    passed_tests = 0
    total_tests = len(TEST_CASES)

    try:
        for test_case in TEST_CASES:
            print(f"\nTEST: {test_case['name']}")
            print("-" * 65)

            try:
                result = ask_passport_question(
                    db,
                    test_case["question"],
                )

                answer = result.get("answer", "")
                sources = result.get("sources", [])

                evaluation = evaluate_answer(
                    answer,
                    sources,
                    test_case,
                )

                print(
                    f"Keyword coverage: "
                    f"{evaluation['keyword_score']:.0%}"
                )
                print(
                    f"Matched keywords: "
                    f"{evaluation['keyword_matches']}"
                )
                print(
                    f"Source check: "
                    f"{'PASS' if evaluation['source_check'] else 'FAIL'}"
                )
                print(
                    f"Refusal detected: "
                    f"{evaluation['refusal_detected']}"
                )
                print(
                    f"Refusal check: "
                    f"{'PASS' if evaluation['refusal_check'] else 'FAIL'}"
                )
                print(f"Sources returned: {len(sources)}")

                if evaluation["passed"]:
                    print("RESULT: PASS")
                    passed_tests += 1
                else:
                    print("RESULT: FAIL")

                if not evaluation["source_check"]:
                    print("WARNING: Unexpected source count.")

                print("\nAnswer preview:")
                print(answer[:400])

            except Exception as error:  # noqa: BLE001
                print(f"ERROR: {error}")
                print("RESULT: FAIL")

    finally:
        db.close()

    print("\n" + "=" * 65)
    print("NAGRIKAI ANSWER EVALUATION SUMMARY")
    print("=" * 65)
    print(f"Total tests: {total_tests}")
    print(f"Passed: {passed_tests}")
    print(f"Failed: {total_tests - passed_tests}")
    print(
        f"Evaluation pass rate: "
        f"{passed_tests / total_tests * 100:.2f}%"
    )
    print("=" * 65)


if __name__ == "__main__":
    main()
