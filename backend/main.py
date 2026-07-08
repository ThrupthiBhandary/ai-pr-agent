import os
import traceback
from fastapi import FastAPI, Request

from backend.task_detector import detect_task
from backend.file_extractor import extract_filename
from backend.rag import retrieve_file
from backend.llm import generate_code
from backend.review import ai_review
from backend.git_ops import (
    clone_repo,
    update_file,
    create_pr,
    add_pr_comment,
)
from backend.validator import (
    clean_generated_code,
    validate_generated_code,
    validation_report,
)
from backend.email_service import send_merge_email

app = FastAPI()


# =====================================================
# LOGGING
# =====================================================

def log(title):
    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)


# =====================================================
# GENERATE + VALIDATE CODE
# =====================================================

def generate_valid_code(issue, file_path=None):

    for attempt in range(3):

        print(f"\nGeneration Attempt {attempt + 1}/3")

        code = generate_code(
            issue=issue,
            file_path=file_path
        )

        code = clean_generated_code(code)

        ok, reason = validate_generated_code(
            code,
            issue
        )

        validation_report(
            file_path,
            code,
            issue
        )

        if ok:
            return code

        print("Validation failed:", reason)

    raise Exception(
        "Unable to generate valid code after 3 attempts."
    )


# =====================================================
# WEBHOOK
# =====================================================

@app.post("/webhook")
async def github_webhook(request: Request):

    payload = await request.json()

    # -------------------------------------------------
    # ISSUE OPENED
    # -------------------------------------------------

    if "issue" in payload and payload.get("action") == "opened":

        issue = payload["issue"]

        issue_title = issue["title"]
        issue_body = issue.get("body") or ""

        issue_text = f"{issue_title}\n{issue_body}"

        repo_url = payload["repository"]["clone_url"]

        try:

            log("STEP 1 - CLONE REPOSITORY")

            repo_path = clone_repo(repo_url)

            log("STEP 2 - TASK DETECTION")

            task = detect_task(
                issue_title,
                issue_body
            )

            print("Detected Task:", task)

            log("STEP 3 - FILE DETECTION")

            filename = extract_filename(issue_text)

            print("Filename:", filename)

            file_path = None
            old_code = ""
            new_code = ""

            if filename:
                file_path = os.path.join(
                    repo_path,
                    filename
                )
                        # =====================================================
            # CREATE FILE
            # =====================================================

            if task == "CREATE_FILE":

                if not filename:
                    raise Exception("Filename not detected.")

                log("STEP 4 - GENERATE NEW FILE")

                new_code = generate_valid_code(
                    issue=issue_text,
                    file_path=file_path
                )

                update_file(file_path, new_code)

            # =====================================================
            # DELETE FILE
            # =====================================================

            elif task == "DELETE_FILE":

                if not filename:
                    raise Exception("Filename not detected.")

                if not os.path.exists(file_path):
                    raise Exception(f"{filename} does not exist.")

                with open(
                    file_path,
                    "r",
                    encoding="utf-8",
                    errors="ignore"
                ) as f:

                    old_code = f.read()

                os.remove(file_path)

                print("Deleted:", file_path)

                new_code = ""

            # =====================================================
            # CODE CHANGE / UPDATE
            # =====================================================

            else:

                if filename:

                    file_path = os.path.join(
                        repo_path,
                        filename
                    )

                else:

                    log("RAG SEARCH")

                    file_path = retrieve_file(
                        issue_text,
                        repo_path
                    )

                if file_path is None:
                    raise Exception("No relevant file found.")

                print("Selected File:", file_path)

                if os.path.exists(file_path):

                    with open(
                        file_path,
                        "r",
                        encoding="utf-8",
                        errors="ignore"
                    ) as f:

                        old_code = f.read()

                log("STEP 4 - GENERATE UPDATED CODE")

                new_code = generate_valid_code(
                    issue=issue_text,
                    file_path=file_path
                )

                update_file(
                    file_path,
                    new_code
                )

            # =====================================================
            # AI REVIEW
            # =====================================================

            log("STEP 5 - AI REVIEW")

            try:

                review = ai_review(
                    issue=issue_text,
                    old_code=old_code,
                    new_code=new_code
                )

            except Exception:

                traceback.print_exc()

                review = "AI review unavailable."

            print(review)

            # =====================================================
            # CREATE PR
            # =====================================================

            log("STEP 6 - CREATE PR")

            pr_number = create_pr(
                repo_path=repo_path,
                repo_url=repo_url,
                issue_title=f"AI: {issue_title}",
                task_type=task,
                files_changed=filename or file_path,
                review=review,
            )

            if pr_number:

                add_pr_comment(
                    repo_url,
                    pr_number,
                    review
                )

            return {
                "status": "success",
                "pr_created": bool(pr_number),
                "task": task,
                "file": filename or file_path,
            }

        except Exception:

            traceback.print_exc()

            return {
                "status": "failed",
                "error": traceback.format_exc()
            }
        # -------------------------------------------------
    # PULL REQUEST MERGED
    # -------------------------------------------------

    if (
        "pull_request" in payload
        and payload.get("action") == "closed"
    ):

        pr = payload["pull_request"]

        if pr["merged"]:

            log("PR MERGED")

            try:

                send_merge_email(
                    repo=payload["repository"]["full_name"],
                    pr_title=pr["title"],
                    pr_url=pr["html_url"],
                    merged_by=pr["merged_by"]["login"],
                )

                print("Merge email sent.")

                return {
                    "status": "merge_notification_sent"
                }

            except Exception:

                traceback.print_exc()

                return {
                    "status": "merge_notification_failed"
                }

    # -------------------------------------------------
    # IGNORE OTHER EVENTS
    # -------------------------------------------------

    return {
        "message": "ignored"
    }