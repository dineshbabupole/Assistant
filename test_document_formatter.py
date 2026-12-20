
from document_formatter import DocumentFormatter


def main():

    print("\n===== JARVIS DOCUMENT FORMATTER TEST =====\n")

    formatter = DocumentFormatter(
        "image_formatting.json"
    )

    input_path = input(
        "Enter the target DOCX path: "
    ).strip().strip('"')

    output_path = input(
        "Enter the output DOCX path: "
    ).strip().strip('"')

    try:

        result = formatter.format_document(
            input_path,
            output_path
        )

        print("\n===== RESULT =====")
        print(result)

    except Exception as error:

        print("\nFormatting failed:")
        print(error)


if __name__ == "__main__":
    main()
