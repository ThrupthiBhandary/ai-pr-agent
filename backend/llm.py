import requests
import os

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "qwen2.5-coder:1.5b"


def generate_code(issue, file_path=None):

    code_context = ""

    # Load existing code if file exists
    if file_path and os.path.exists(file_path):
        with open(file_path, "r", errors="ignore", encoding="utf-8") as f:
            code_context = f.read()

    prompt = f"""
You are a professional software developer.

GitHub Issue:
{issue}

Existing Code:
{code_context}

Instructions:
1. Write ONLY the code required to solve the issue.
2. Do NOT add explanations.
3. Do NOT add unnecessary styling, comments, or placeholder content.
4. Keep the solution minimal and correct.
5. If creating a new file, generate a minimal valid file structure.
6. If modifying code, change only the necessary parts.

Return ONLY the final code.
"""

    try:

        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "prompt": prompt,
                "stream": False
            },
            timeout=120
        )

        response.raise_for_status()

        result = response.json()["response"]

        # Remove accidental markdown blocks like ```html
        result = result.replace("```", "").strip()

        return result

    except Exception as e:

        print("LLM generation failed:", str(e))
        return ""