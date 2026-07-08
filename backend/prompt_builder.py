import os
import re


LANGUAGE_MAP = {
    ".html": "HTML",
    ".css": "CSS",
    ".js": "JavaScript",
    ".jsx": "React JSX",
    ".ts": "TypeScript",
    ".tsx": "React TypeScript",
    ".py": "Python",
    ".java": "Java",
    ".cpp": "C++",
    ".c": "C",
    ".json": "JSON",
    ".md": "Markdown"
}


def detect_language(file_path):

    if not file_path:
        return "Programming"

    ext = os.path.splitext(file_path)[1].lower()

    return LANGUAGE_MAP.get(ext, "Programming")


def clean_issue(issue: str):

    if not issue:
        return ""

    # Remove GitHub URLs
    issue = re.sub(r"https?://\S+", "", issue)

    # Collapse blank lines
    issue = re.sub(r"\n\s*\n", "\n", issue)

    return issue.strip()


def language_rules(language):

    rules = {
        "HTML":
"""
Generate one complete HTML5 page.
Include <html>, <head> and <body>.
Do not omit closing tags.
""",

        "CSS":
"""
Generate one complete CSS stylesheet.
Return only CSS.
""",

        "JavaScript":
"""
Generate ONE complete JavaScript file.

Assume it runs in the browser.

If UI is requested, use DOM APIs.

Do not return partial functions.

Do not truncate output.

Finish every function.
""",

        "React JSX":
"""
Generate one complete React functional component.

Use hooks when necessary.

Export default component.
""",

        "React TypeScript":
"""
Generate one complete React TypeScript component.

Export default component.
""",

        "Python":
"""
Generate one complete executable Python file.

Include imports if needed.
""",

        "Java":
"""
Generate one complete compilable Java class.
""",

        "C++":
"""
Generate one complete compilable C++ program.
""",

        "C":
"""
Generate one complete C program.
"""
    }

    return rules.get(language, "Generate one complete source file.")


def build_prompt(issue, code_context="", file_path=None):

    language = detect_language(file_path)

    issue = clean_issue(issue)

    common_rules = f"""
You are an expert {language} software engineer.

Return ONLY source code.

Never explain.

Never use markdown.

Never output ```.

Never output <think>.

Never say "Here is the code."

Never stop before the file is complete.

Never truncate output.

Generate production-quality code.

{language_rules(language)}
"""

    # ---------------- UPDATE FILE ----------------

    if code_context.strip():

        return f"""
{common_rules}

GitHub Issue:
{issue}

Current Source Code:

{code_context}

Task:

Modify ONLY what is necessary.

Preserve coding style.

Keep existing functionality.

Return the COMPLETE updated file.
"""

    # ---------------- CREATE FILE ----------------

    return f"""
{common_rules}

GitHub Issue:
{issue}

Task:

Generate a COMPLETE new file.

Start immediately with source code.

Return only the final file.
"""