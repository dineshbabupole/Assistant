
from file_manager import FileManager

manager = FileManager()

print("Open a saved PDF, DOCX, TXT or code file.")
input("Press Enter after opening and focusing the document...")

document, message = manager.get_active_document()

print("\nJARVIS RESULT:")
print(message)

if document:
    print("\nDetected file path:")
    print(document)
