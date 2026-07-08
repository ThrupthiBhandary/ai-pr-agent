import os
import re


# =====================================================
# VALIDATE GENERATED CODE
# =====================================================

def validate_generated_code(code: str, issue: str = ""):

    if code is None:
        return False, "Generated code is None."

    code = code.strip()
    issue = issue.lower()

    # -------------------------------------------------
    # Allow empty/blank files when requested
    # -------------------------------------------------

    empty_keywords = [
        "empty file",
        "blank file",
        "create empty",
        "create blank",
        "empty html",
        "empty css",
        "empty js",
        "empty jsx",
        "empty ts",
        "empty tsx",
        "empty py",
        "empty java",
        "empty cpp",
        "empty c",
        "empty json",
        "empty md",
        "empty txt"
    ]

    allow_empty = any(keyword in issue for keyword in empty_keywords)

    if allow_empty:

        if code == "":
            return True, "Empty file requested."

        if len(code) < 20:
            return True, "Small file accepted."

    # -------------------------------------------------
    # Empty output
    # -------------------------------------------------

    if code == "":
        return False, "Generated code is empty."

    if len(code) < 20:
        return False, "Generated code is too short."

    # -------------------------------------------------
    # Markdown detection
    # -------------------------------------------------

    markdown_patterns = [
        "```",
        "```python",
        "```javascript",
        "```html",
        "```css",
        "```java"
    ]

    for pattern in markdown_patterns:

        if pattern in code:
            return False, "Markdown detected."

    # -------------------------------------------------
    # Think blocks
    # -------------------------------------------------

    if "<think>" in code.lower():
        return False, "Reasoning block detected."

    # -------------------------------------------------
    # Explanation detection
    # -------------------------------------------------

    bad_prefixes = [
        "here is",
        "here's",
        "sure",
        "certainly",
        "below is",
        "the following"
    ]

    lower = code.lower()

    for prefix in bad_prefixes:

        if lower.startswith(prefix):
            return False, "Model returned explanation."

    # -------------------------------------------------
    # Refusal detection
    # -------------------------------------------------

    bad_responses = [
        "i can't",
        "i cannot",
        "sorry",
        "as an ai",
        "unable to",
        "i'm unable",
        "i do not have"
    ]

    for text in bad_responses:

        if text in lower:
            return False, "Model refused request."

    # -------------------------------------------------
    # Bracket validation
    # -------------------------------------------------

    if code.count("{") != code.count("}"):
        return False, "Unbalanced curly braces."

    if code.count("(") != code.count(")"):
        return False, "Unbalanced parentheses."

    if code.count("[") != code.count("]"):
        return False, "Unbalanced square brackets."

    return True, "Validation successful."


# =====================================================
# CLEAN MODEL OUTPUT
# =====================================================

def clean_generated_code(code):

    if code is None:
        return ""

    code = re.sub(r"```[a-zA-Z]*", "", code)
    code = code.replace("```", "")

    # Remove <think>...</think>
    code = re.sub(
        r"<think>.*?</think>",
        "",
        code,
        flags=re.DOTALL | re.IGNORECASE
    )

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

        if code.startswith(prefix):
            code = code[len(prefix):].strip()

    return code.strip()


# =====================================================
# DETECT FILE TYPE
# =====================================================

def detect_language(file_path):

    if not file_path:
        return "Unknown"

    ext = os.path.splitext(file_path)[1].lower()

    mapping = {
        ".py": "Python",
        ".js": "JavaScript",
        ".jsx": "React JSX",
        ".ts": "TypeScript",
        ".tsx": "React TypeScript",
        ".html": "HTML",
        ".css": "CSS",
        ".java": "Java",
        ".cpp": "C++",
        ".c": "C",
        ".json": "JSON",
        ".md": "Markdown"
    }

    return mapping.get(ext, "Unknown")


# =====================================================
# VALIDATION REPORT
# =====================================================

def validation_report(file_path, code, issue=""):

    language = detect_language(file_path)

    valid, reason = validate_generated_code(
        code,
        issue
    )

    print("\n========== VALIDATOR ==========")
    print("Language  :", language)
    print("Characters:", len(code))
    print("Status    :", "PASS" if valid else "FAIL")
    print("Reason    :", reason)
    print("===============================\n")

    return valid