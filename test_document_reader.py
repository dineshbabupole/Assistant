
from file_manager import FileManager
from document_reader import DocumentReader

manager = FileManager()
reader = DocumentReader()

document, message = manager.get_active_document()

print(message)

if document:
    content, result = reader.read_document(document)

    print("\nRESULT:")
    print(result)

    if content:
        print("\nTotal characters:", len(content))
        print("Total words:", len(content.split()))

        output_file = document.parent / "jarvis_extracted_test.txt"
        output_file.write_text(content, encoding="utf-8")

        print("\nSaved extracted content to:")
        print(output_file)
