import re


def extract_filename(issue_text):

    pattern = r"\b[\w\-]+\.(html|js|py|css|jsx|ts|tsx|java|cpp|c|json)\b"

    match = re.search(pattern, issue_text)

    if match:
        return match.group(0)

    return None