import re
import os


SUPPORTED_EXTENSIONS = (
    ".html",
    ".css",
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".py",
    ".java",
    ".cpp",
    ".c",
    ".json",
    ".md",
    ".txt",
    ".xml",
    ".yml",
    ".yaml",
    ".sql",
    ".sh"
)


def extract_filename(issue_text):

    text = issue_text.replace("\\", "/")

    # Matches:
    # login.html
    # src/app/page.tsx
    # backend/main.py
    # assets/css/style.css

    pattern = r"[A-Za-z0-9_\-./]+\.[A-Za-z0-9]+"

    matches = re.findall(pattern, text)

    if not matches:

        print("Filename: None")

        return None

    for match in matches:

        filename = match.strip()

        # Remove punctuation from the end
        filename = filename.rstrip(".,:;!?)]}\"'")

        ext = os.path.splitext(filename)[1].lower()

        if ext in SUPPORTED_EXTENSIONS:

            print("Filename:", filename)

            return filename

    print("Filename: None")

    return None