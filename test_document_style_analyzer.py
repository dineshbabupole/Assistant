
import json

from document_style_analyzer import DocumentStyleAnalyzer


analyzer = DocumentStyleAnalyzer()

file_path = input(
    "Enter reference DOCX path: "
).strip().strip('"')

profile, message = analyzer.extract_styles(file_path)

print("\nJARVIS:", message)

if profile:

    print("\nEXTRACTED FORMATTING PROFILE:\n")

    print(
        json.dumps(
            profile,
            indent=4
        )
    )

    with open(
        "reference_formatting.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            profile,
            file,
            indent=4
        )

    print("\nProfile saved to reference_formatting.json")
