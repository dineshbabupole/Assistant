
import json

from formatting_vision import FormattingVision


def main():

    print("\n===== JARVIS FORMATTING VISION TEST =====")

    image_path = input(
        "\nEnter the formatting image path: "
    ).strip().strip('"')

    analyzer = FormattingVision()

    profile, message = analyzer.analyze_formatting_image(
        image_path
    )

    print("\n" + message)

    if profile is None:
        return

    print("\n===== EXTRACTED FORMATTING PROFILE =====")

    print(
        json.dumps(
            profile,
            indent=4,
            ensure_ascii=False
        )
    )

    output_path = "image_formatting.json"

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
        f"\nFormatting profile saved to: {output_path}"
    )


if __name__ == "__main__":
    main()
