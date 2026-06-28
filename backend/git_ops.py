import git
import os
import time
import requests
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()


# ---------------- DELETE OLD AI BRANCHES ----------------
def delete_old_ai_branches(repo_path):

    repo = git.Repo(repo_path)

    try:
        origin = repo.remote(name="origin")
    except:
        origin = None

    current_branch = repo.active_branch.name

    for branch in repo.branches:

        if branch.name.startswith("ai-fix-") and branch.name != current_branch:

            try:

                if origin:
                    try:
                        origin.push(refspec=f":{branch.name}")
                    except:
                        pass

                repo.git.branch("-D", branch.name)

                print("Deleted old branch:", branch.name)

            except Exception as e:
                print("Branch delete skipped:", e)


# ---------------- CLONE REPOSITORY ----------------
def clone_repo(repo_url):

    repo_name = repo_url.split("/")[-1].replace(".git", "")
    repo_path = os.path.join("repos", repo_name)

    if os.path.exists(repo_path):
        print("Repo already exists:", repo_path)
        return repo_path

    repo = git.Repo.clone_from(repo_url, repo_path)

    print("Repo cloned at:", repo_path)

    return repo_path


# ---------------- UPDATE FILE ----------------
def update_file(file_path, content):

    os.makedirs(os.path.dirname(file_path), exist_ok=True)

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content)

    print("File updated:", file_path)


# ---------------- AI WIKI UPDATE ----------------
# ---------------- AI WIKI UPDATE ----------------
def update_ai_wiki(repo_path, repo_url, issue_title, branch_name, pr_url, task_type, files_changed, review):

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    entry = f"""
## 🧾 Issue
{issue_title}

**Time:** {timestamp}

**Branch:** {branch_name}

**Pull Request:** {pr_url}

### 🔧 Task Type
{task_type}

### 📂 Files Modified
{files_changed}

### 🤖 AI Review
{review}

---

"""

    # ---------- LOCAL LOG ----------
    try:
        log_file = os.path.join(repo_path, "AI_AGENT_LOG.md")

        with open(log_file, "a", encoding="utf-8") as f:
            f.write(entry)

        print("Local AI log updated")

    except Exception as e:
        print("Local log error:", e)

    # ---------- GITHUB WIKI ----------
    try:

        wiki_repo_url = repo_url.replace(".git", ".wiki.git")
        wiki_path = os.path.join(repo_path, "repo_wiki")

        # Clone wiki if not exists
        if not os.path.exists(wiki_path):
            print("Cloning wiki...")
            git.Repo.clone_from(wiki_repo_url, wiki_path)

        wiki_repo = git.Repo(wiki_path)

        # Pull latest changes
        try:
            wiki_repo.git.pull("origin", "master")
        except Exception as e:
            print("Wiki pull skipped:", e)

        wiki_file = os.path.join(wiki_path, "Home.md")

        # Create file if missing
        if not os.path.exists(wiki_file):
            open(wiki_file, "w").close()

        with open(wiki_file, "a", encoding="utf-8") as f:
            f.write(entry)

        wiki_repo.git.add(A=True)
        wiki_repo.index.commit("Update AI Agent Wiki Log")
        wiki_repo.remote(name="origin").push()

        print("GitHub Wiki updated")

    except Exception as e:
        print("Wiki update failed:", e)


    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    entry = f"""
## 🧾 Issue
{issue_title}

**Time:** {timestamp}

**Branch:** {branch_name}

**Pull Request:** {pr_url}

### 🔧 Task Type
{task_type}

### 📂 Files Modified
{files_changed}

### 🤖 AI Review
{review}

---

"""

    # ---------- LOCAL LOG ----------
    try:
        log_file = os.path.join(repo_path, "AI_AGENT_LOG.md")

        with open(log_file, "a", encoding="utf-8") as f:
            f.write(entry)

        print("Local AI log updated")

    except Exception as e:
        print("Local log error:", e)

    # ---------- GITHUB WIKI ----------
# ---------- GITHUB WIKI ----------
try:

    wiki_repo_url = repo_url.replace(".git", ".wiki.git")
    wiki_path = "repo_wiki"

    if not os.path.exists(wiki_path):
        git.Repo.clone_from(wiki_repo_url, wiki_path)

    wiki_repo = git.Repo(wiki_path)

    # pull latest changes to avoid push conflicts
    try:
        wiki_repo.git.pull("origin", "master")
    except:
        pass

    wiki_file = os.path.join(wiki_path, "Home.md")

    with open(wiki_file, "a", encoding="utf-8") as f:
        f.write(entry)

    wiki_repo.git.add(A=True)
    wiki_repo.index.commit("Update AI Agent Wiki Log")
    wiki_repo.remote(name="origin").push()

    print("GitHub Wiki updated")

except Exception as e:
    print("Wiki update failed:", e)



# ---------------- CREATE PR ----------------
def create_pr(repo_path, repo_url, issue_title, task_type="CODE_CHANGE", files_changed="- unknown", review="Auto generated fix"):

    repo = git.Repo(repo_path)

    delete_old_ai_branches(repo_path)

    branch_name = f"ai-fix-{int(time.time())}"

    repo.git.checkout("-b", branch_name)

    repo.git.add(A=True)

    repo.index.commit(issue_title)

    origin = repo.remote(name="origin")

    origin.push(branch_name)

    print("Branch pushed:", branch_name)

    token = os.getenv("GITHUB_TOKEN")

    if token is None:
        print("GitHub token not found. Cannot create PR.")
        return None

    repo_name = repo_url.replace("https://github.com/", "").replace(".git", "")

    url = f"https://api.github.com/repos/{repo_name}/pulls"

    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github+json"
    }

    data = {
        "title": issue_title,
        "head": branch_name,
        "base": "main",
        "body": "Automated fix generated by AI PR agent"
    }

    response = requests.post(url, headers=headers, json=data)

    if response.status_code == 201:

        pr_data = response.json()
        pr_number = pr_data["number"]
        pr_url = pr_data["html_url"]

        print("Pull Request created:", pr_url)

        update_ai_wiki(
            repo_path,
            repo_url,
            issue_title,
            branch_name,
            pr_url,
            task_type,
            files_changed,
            review
        )

        return pr_number

    else:
        print("PR creation failed:", response.text)
        return None


# ---------------- ADD AI REVIEW COMMENT ----------------
def add_pr_comment(repo_url, pr_number, review):

    token = os.getenv("GITHUB_TOKEN")

    if token is None:
        print("GitHub token not found. Cannot add comment.")
        return

    repo_name = repo_url.replace("https://github.com/", "").replace(".git", "")

    url = f"https://api.github.com/repos/{repo_name}/issues/{pr_number}/comments"

    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github+json"
    }

    data = {
        "body": f"### 🤖 AI Code Review\n\n{review}"
    }

    response = requests.post(url, headers=headers, json=data)

    if response.status_code == 201:
        print("AI review comment added to PR")
    else:
        print("Failed to add review:", response.text)
