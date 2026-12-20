
from file_manager import FileManager

fm = FileManager()

print("\n--- SEARCH BY NAME ---")
print(fm.search_files("resume"))

print("\n--- SEARCH BY EXTENSION ---")
print(fm.search_by_extension("java"))

print("\n--- SEARCH PDF FILES ---")
print(fm.search_by_extension("pdf"))
