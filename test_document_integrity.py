
from pathlib import Path
from document_integrity_checker import DocumentIntegrityChecker


def main():

    print("\n===== JARVIS DOCUMENT INTEGRITY TEST =====")

    original_path = input(
        "\nEnter original DOCX path: "
    ).strip().strip('"')

    formatted_path = input(
        "Enter formatted DOCX path: "
    ).strip().strip('"')

    checker = DocumentIntegrityChecker()

    try:

        result = checker.compare_documents(
            original_path,
            formatted_path
        )

        print("\n===== INTEGRITY CHECK RESULTS =====")

        for check, passed in result["checks"].items():

            status = "PASS" if passed else "FAIL"

            print(f"{check}: {status}")

        print("\n===== FINAL RESULT =====")

        print("Success:", result["success"])
        print("Message:", result["message"])

    except Exception as error:

        print("\nINTEGRITY TEST FAILED")
        print("Error:", error)


if __name__ == "__main__":
    main()
