
import json

from document_structure_analyzer import (
    DocumentStructureAnalyzer
)


def main():

    print("\n===== JARVIS DOCUMENT STRUCTURE TEST =====")

    file_path = input(
        "\nEnter target DOCX path: "
    ).strip().strip('"')

    analyzer = DocumentStructureAnalyzer()

    profile, message = analyzer.analyze_document(
        file_path
    )

    print("\n" + message)

    if profile is None:
        return

    print("\n===== DOCUMENT STRUCTURE =====")

    print(
        json.dumps(
            profile,
            indent=4,
            ensure_ascii=False
        )
    )

    output_path = "document_structure.json"

    with open(
        output_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            profile,
            file,
            indent=4,
            ensure_ascii=False
        )

    print(
        f"\nAnalysis saved to: {output_path}"
    )


if __name__ == "__main__":
    main()
