import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "qwen2.5-coder:1.5b"


def ai_review(issue, old_code, new_code):

    prompt = f"""
You are reviewing a pull request.

Issue:
{issue}

Old Code:
{old_code}

New Code:
{new_code}

Instructions:
- Keep the review SHORT.
- Maximum 3 bullet points.
- Do NOT write paragraphs.
- Do NOT explain too much.
- If the code is correct, say "Looks good".

Return format:

✔ Result: <1 short sentence>

Suggestions:
- suggestion 1
- suggestion 2
"""

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "prompt": prompt,
            "stream": False
        }
    )

    result = response.json()["response"]

    # remove accidental markdown formatting
    result = result.replace("```", "").strip()

    return result