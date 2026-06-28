

from fastapi import FastAPI, Request
from backend.rag import retrieve_file, index_repo
from backend.llm import generate_code
from backend.git_ops import clone_repo, update_file, create_pr, add_pr_comment
from backend.review import ai_review
from backend.task_detector import detect_task
from backend.file_extractor import extract_filename
from backend.email_service import send_merge_email
import os

app = FastAPI()


@app.post("/webhook")
async def github_webhook(request: Request):

    payload = await request.json()

    # ---------------------------------------------------
    # HANDLE ISSUE EVENT (AI creates PR)
    # ---------------------------------------------------

    if "issue" in payload and payload.get("action") == "opened":

        issue_title = payload["issue"]["title"]
        issue_body = payload["issue"]["body"]
        repo_url = payload["repository"]["clone_url"]

        print("\n--- New Issue Received ---")
        print("Title:", issue_title)
        print("Body:", issue_body)

        try:

            # ---------- CLONE REPO ----------
            repo_path = clone_repo(repo_url)

            # ---------- TASK DETECTION ----------
            task = detect_task(issue_title, issue_body)
            print("Detected task:", task)

            # ---------- EXTRACT FILENAME ----------
            filename = extract_filename(issue_title + " " + issue_body)

            file_path = None
            old_code = ""
            new_code = ""

            if filename:
                file_path = os.path.join(repo_path, filename)

            # ---------- CREATE FILE ----------
            if task == "CREATE_FILE":

                if not filename:
                    return {"message": "No filename detected"}

                new_code = generate_code(issue_title)

                update_file(file_path, new_code)

            # ---------- DELETE FILE ----------
            elif task == "DELETE_FILE":

                if not filename:
                    return {"message": "No filename detected"}

                if os.path.exists(file_path):

                    with open(file_path, "r", encoding="utf-8") as f:
                        old_code = f.read()

                    os.remove(file_path)
                    print("File deleted:", file_path)

                new_code = ""

            # ---------- UPDATE FILE ----------
            elif task == "UPDATE_FILE":

                if filename:
                    file_path = os.path.join(repo_path, filename)

                else:

                    print("Filename not provided → using RAG")

                    file_path = retrieve_file(issue_title + " " + issue_body, repo_path)

                    if file_path is None:
                        return {"message": "No relevant file found"}

                if os.path.exists(file_path):
                    with open(file_path, "r", encoding="utf-8") as f:
                        old_code = f.read()

                new_code = generate_code(issue_title, file_path)

                update_file(file_path, new_code)

            # ---------- COMPLEX CHANGE ----------
            elif task == "CODE_CHANGE":

                file_path = retrieve_file(issue_title + " " + issue_body, repo_path)

                if file_path is None:
                    return {"message": "No relevant file found"}

                with open(file_path, "r", encoding="utf-8") as f:
                    old_code = f.read()

                new_code = generate_code(issue_title, file_path)

                update_file(file_path, new_code)

            else:
                return {"message": "unknown task"}

            # ---------- AI REVIEW ----------
            review = ai_review(
                issue=f"{issue_title}\n{issue_body}",
                old_code=old_code,
                new_code=new_code
            )

            print("\n--- AI Review Generated ---")

            # ---------- CREATE PR ----------
            pr_number = create_pr(repo_path, repo_url, issue_title,task,filename,review)

            # ---------- ADD REVIEW COMMENT ----------
            if pr_number:
                add_pr_comment(repo_url, pr_number, review)

            return {
                "status": "workflow completed",
                "pr_created": bool(pr_number)
            }

        except Exception as e:

            print("ERROR:", str(e))
            return {"error": str(e)}

    # ---------------------------------------------------
    # HANDLE PULL REQUEST MERGE EVENT
    # ---------------------------------------------------

    if "pull_request" in payload and payload.get("action") == "closed":

        pr = payload["pull_request"]

        # check if merged
        if pr["merged"]:

            pr_title = pr["title"]
            pr_url = pr["html_url"]

            repo = payload["repository"]["full_name"]

            # email of person who merged
            merged_by = pr["merged_by"]["login"]

            print("\n--- PR MERGED ---")
            print("Title:", pr_title)

            try:

                # Send email notification
                send_merge_email(
                    repo=repo,
                    pr_title=pr_title,
                    pr_url=pr_url,
                    merged_by=merged_by
                )

                return {"message": "merge email sent"}

            except Exception as e:

                print("Email error:", e)
                return {"error": str(e)}

    return {"message": "event ignored"}
