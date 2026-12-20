
from file_manager import FileManager
from document_reader import DocumentReader
from document_assistant import JarvisDocumentAssistant


manager = FileManager()
reader = DocumentReader()
assistant = JarvisDocumentAssistant()


document, message = manager.get_active_document()

print(message)

if document:

    content, result = reader.read_document(document)

    print(result)

    if content:

        print("\nChoose a test:")
        print("1. Explain document")
        print("2. Summarize document")
        print("3. Find a word")

        choice = input("\nEnter choice: ").strip()

        if choice == "1":

            answer = assistant.explain_document(content)

        elif choice == "2":

            answer = assistant.summarize_document(content)

        elif choice == "3":

            keyword = input("Enter the word to find: ")

            answer = assistant.find_in_document(
                content,
                keyword
            )

        else:

            answer = "Invalid choice."

        print("\nJARVIS RESULT:\n")
        print(answer)
