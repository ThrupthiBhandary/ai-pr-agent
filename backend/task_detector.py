import re


def detect_task(issue_title, issue_body):

    text = f"{issue_title} {issue_body}".lower()

    print("\n========== TASK DETECTOR ==========")
    print("Input:", text)

    # -------------------------------------------------
    # CREATE FILE
    # -------------------------------------------------

    create_patterns = [
        r"\bcreate\b",
        r"\badd new file\b",
        r"\bgenerate\b",
        r"\bmake\b",
        r"\bnew file\b"
    ]

    for pattern in create_patterns:
        if re.search(pattern, text):
            print("Detected: CREATE_FILE")
            print("===================================\n")
            return "CREATE_FILE"

    # -------------------------------------------------
    # DELETE FILE
    # -------------------------------------------------

    delete_patterns = [
        r"\bdelete\b",
        r"\bremove\b",
        r"\berase\b"
    ]

    for pattern in delete_patterns:
        if re.search(pattern, text):
            print("Detected: DELETE_FILE")
            print("===================================\n")
            return "DELETE_FILE"

    # -------------------------------------------------
    # UPDATE SPECIFIC FILE
    # -------------------------------------------------

    update_patterns = [
        r"\bupdate\b",
        r"\bmodify\b",
        r"\bedit\b",
        r"\bchange\b"
    ]

    for pattern in update_patterns:
        if re.search(pattern, text):
            print("Detected: UPDATE_FILE")
            print("===================================\n")
            return "UPDATE_FILE"

    # -------------------------------------------------
    # EVERYTHING ELSE
    # -------------------------------------------------

    print("Detected: CODE_CHANGE")
    print("===================================\n")

    return "CODE_CHANGE"