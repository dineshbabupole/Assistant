from pathlib import Path

home = Path.home()

folders = [
    home / "OneDrive" / "Desktop",
    home / "OneDrive" / "Documents",
    home / "OneDrive" / "Downloads",
    home / "OneDrive" / "Desktop" / "Voice_Assistant"
]

for folder in folders:
    print(folder)
    print("Exists:", folder.exists())
    print()
