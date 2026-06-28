import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "qwen2.5-coder:1.5b"


def detect_task(issue_title, issue_body):

    prompt = f"""
Classify the GitHub issue into ONE of these categories:

CREATE_FILE
DELETE_FILE
CODE_CHANGE

Definitions:

CREATE_FILE → ONLY when a NEW file name is explicitly mentioned to create.
Example: "create contact.html"

DELETE_FILE → user wants to delete an entire file
Example: "delete contact.html"

CODE_CHANGE → any bug fix, feature request, refactor, or modification in the codebase.

Issue Title:
{issue_title}

Issue Description:
{issue_body}

Return ONLY the category name.
"""

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "prompt": prompt,
            "stream": False
        }
    )

    result = response.json()["response"].upper()

    if "CREATE_FILE" in result:
        return "CREATE_FILE"

    if "DELETE_FILE" in result:
        return "DELETE_FILE"

    return "CODE_CHANGE"