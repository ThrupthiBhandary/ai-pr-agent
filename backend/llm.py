import os
import re
import time
import traceback
import requests

from backend.prompt_builder import build_prompt

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "qwen2.5:3b"

MAX_RETRIES = 3


def clean_response(text):

    if not text:
        return ""

    # Remove markdown code fences
    text = re.sub(r"```[a-zA-Z]*", "", text)
    text = text.replace("```", "")

    # Remove <think> blocks (Qwen-style reasoning)
    text = re.sub(
        r"<think>.*?</think>",
        "",
        text,
        flags=re.DOTALL | re.IGNORECASE
    )

    # Remove common unwanted prefixes
    prefixes = [
        "Here is the code:",
        "Here's the code:",
        "Here is your code:",
        "Sure!",
        "Certainly!",
        "Below is the code:",
        "Output:",
        "Answer:"
    ]

    for prefix in prefixes:
        if text.startswith(prefix):
            text = text[len(prefix):].strip()

    return text.strip()


def generate_code(issue, file_path=None):

    code_context = ""

    if file_path and os.path.exists(file_path):

        with open(
            file_path,
            "r",
            encoding="utf-8",
            errors="ignore"
        ) as f:

            code_context = f.read()

    prompt = build_prompt(
        issue=issue,
        code_context=code_context,
        file_path=file_path
    )

    for attempt in range(MAX_RETRIES):

        try:

            print("\n" + "=" * 60)
            print("CODE GENERATION")
            print("=" * 60)
            print("Model      :", MODEL)
            print("Attempt    :", attempt + 1)
            print("Target File:", file_path)
            print("=" * 60)

            # ---------------- DEBUG PROMPT ----------------
            print("\n========== PROMPT ==========")
            print(prompt)
            print("============================\n")
            # ----------------------------------------------

            response = requests.post(
                OLLAMA_URL,
                json={
                    "model": MODEL,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0,
                        "top_p": 0.9,
                        "top_k": 20,
                        "repeat_penalty": 1.1,
                        "num_predict": 2048
                    }
                },
                timeout=300
            )

            response.raise_for_status()

            data = response.json()

            if "response" not in data:

                print("Invalid Ollama response:")
                print(data)

                time.sleep(2)
                continue

            # ---------------- DEBUG RAW RESPONSE ----------------
            raw = data["response"]

            print("\n========== RAW MODEL OUTPUT ==========")
            print(repr(raw))
            print("======================================\n")
            # ----------------------------------------------------

            result = clean_response(raw)

            print("\n========== CLEANED OUTPUT ==========")
            print(result)
            print("====================================\n")

            if len(result.strip()) < 20:

                print("Generated code is too small.")

                time.sleep(2)
                continue

            print("Generated", len(result), "characters")

            return result

        except Exception:

            traceback.print_exc()

            time.sleep(2)

    print("LLM failed after maximum retries.")

    return ""