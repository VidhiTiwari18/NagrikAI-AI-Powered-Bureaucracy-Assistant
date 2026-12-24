
from app.database.database import SessionLocal
from app.services.retrieval_service import retrieve_relevant_chunks


TEST_CASES = [
    {
        "name": "Address Proof",
        "question": (
            "Which documents are accepted as proof of present "
            "address for an Indian passport?"
        ),
        "expected_source": "Proof of Present Address",
    },
    {
        "name": "Date of Birth",
        "question": (
            "What documents can an applicant submit as proof "
            "of date of birth for an Indian passport?"
        ),
        "expected_source": "Proof of Date of Birth",
    },
    {
        "name": "Non-ECR Eligibility",
        "question": (
            "Who is eligible for Non-ECR status and what "
            "supporting documents are required?"
        ),
        "expected_source": "Non-ECR Eligibility",
    },
    {
        "name": "Diplomatic Passport - Non-ECR Eligibility",
        "question": (
            "Are holders of diplomatic or official passports "
            "eligible for Non-ECR status?"
        ),
        "expected_source": "Non-ECR Eligibility",
    },
    {
        "name": "Driving Licence - Out of Scope",
        "question": (
            "What documents are required to apply for an "
            "Indian driving licence?"
        ),
        "expected_source": None,
    },
]


def main():
    db = SessionLocal()

    total_relevant_tests = 0
    successful_retrievals = 0
    total_precision = 0.0

    total_out_of_scope_tests = 0
    successful_out_of_scope_tests = 0

    try:
        print("=" * 65)
        print("NAGRIKAI - RAG RETRIEVAL EVALUATION")
        print("=" * 65)

        for case in TEST_CASES:
            print(f"\nTEST: {case['name']}")
            print("-" * 65)

            results = retrieve_relevant_chunks(
                db=db,
                query=case["question"],
                top_k=3,
            )

            expected = case["expected_source"]

            # Evaluate out-of-scope questions
            if expected is None:
                total_out_of_scope_tests += 1

                passed = len(results) == 0

                if passed:
                    successful_out_of_scope_tests += 1

                print("Expected: No relevant source")
                print("Retrieved chunks:", len(results))

                for item in results:
                    print(
                        f"  Source: {item['source_title']} | "
                        f"Score: {item['similarity_score']}"
                    )

                print(
                    "Result:",
                    "PASS" if passed else "FAIL - False Positive",
                )

                continue

            # Evaluate relevant questions
            total_relevant_tests += 1

            relevant_count = sum(
                expected in item["source_title"]
                for item in results
            )

            precision = (
                relevant_count / len(results)
                if results
                else 0.0
            )

            passed = relevant_count > 0

            if passed:
                successful_retrievals += 1

            total_precision += precision

            print("Expected source:", expected)
            print("Retrieved chunks:", len(results))

            for rank, item in enumerate(results, start=1):
                is_relevant = (
                    expected in item["source_title"]
                )

                print(
                    f"\n  Rank: {rank}"
                    f"\n  Source: {item['source_title']}"
                    f"\n  Score: {item['similarity_score']}"
                    f"\n  Relevant: {'Yes' if is_relevant else 'No'}"
                    f"\n  Content: {item['content'][:150]}..."
                )

            print(
                "\nPrecision@3:",
                round(precision, 3),
            )

            print(
                "Result:",
                "PASS" if passed else "FAIL",
            )

        # Final evaluation summary
        print("\n" + "=" * 65)
        print("NAGRIKAI EVALUATION SUMMARY")
        print("=" * 65)

        if total_relevant_tests:
            hit_rate = (
                successful_retrievals / total_relevant_tests
            )

            mean_precision = (
                total_precision / total_relevant_tests
            )

            print(
                "Relevant Question Hit Rate@3:",
                f"{hit_rate:.2%}",
            )

            print(
                "Mean Precision@3:",
                f"{mean_precision:.2%}",
            )

        if total_out_of_scope_tests:
            rejection_rate = (
                successful_out_of_scope_tests
                / total_out_of_scope_tests
            )

            print(
                "Out-of-Scope Rejection Rate:",
                f"{rejection_rate:.2%}",
            )

        print("=" * 65)

    finally:
        db.close()


if __name__ == "__main__":
    main()
