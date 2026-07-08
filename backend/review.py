import requests
import traceback

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "qwen2.5:3b"


def ai_review(issue, old_code, new_code):

    prompt = f"""
You are reviewing a GitHub Pull Request.

Issue:
{issue}

Old Code:
{old_code}

New Code:
{new_code}

Instructions:

Review ONLY the code changes.

Output EXACTLY in this format.

Summary:
<one short sentence>

Suggestions:
- <suggestion>
- <suggestion>

Rules:
- Maximum TWO suggestions.
- Keep each suggestion under 15 words.
- Do NOT explain.
- Do NOT repeat yourself.
- Do NOT use markdown.
- Stop after the second suggestion.
"""

    try:

        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0,
                    "top_p": 0.8,
                    "num_predict": 120
                }
            },
            timeout=180
        )

        print("\n========== AI REVIEW ==========")
        print("Status:", response.status_code)
        print(response.text)
        print("===============================\n")

        response.raise_for_status()

        data = response.json()

        if "response" not in data:
            return "Summary:\nAI review unavailable."

        review = (
            data["response"]
            .replace("```", "")
            .replace("**", "")
            .strip()
        )

        # Remove duplicate consecutive lines
        cleaned = []
        seen = set()

        for line in review.splitlines():

            line = line.strip()

            if not line:
                continue

            if line in seen:
                continue

            seen.add(line)
            cleaned.append(line)

        review = "\n".join(cleaned)

        if len(review) < 10:
            return """Summary:
Looks good.

Suggestions:
- No major issues found.
"""

        return review

    except Exception:

        traceback.print_exc()

        return """Summary:
AI review unavailable.

Suggestions:
- Review manually.
"""