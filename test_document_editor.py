
from document_editor import DocumentEditor

editor = DocumentEditor()

file_path = input("Document path: ").strip()
text_to_remove = input("Text to remove: ")

success, message = editor.remove_text(
    file_path,
    text_to_remove
)

print("\nJARVIS:", message)
