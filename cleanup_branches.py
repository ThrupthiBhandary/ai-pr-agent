import requests
import os
from dotenv import load_dotenv

load_dotenv()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

# CHANGE THIS
REPO = "https://github.com/ThrupthiBhandary/test-todo.git"

headers = {
    "Authorization": f"token {GITHUB_TOKEN}",
    "Accept": "application/vnd.github+json"
}

url = f"https://api.github.com/repos/{REPO}/branches"

response = requests.get(url, headers=headers)

data = response.json()

# Debug if GitHub returns error
if isinstance(data, dict) and data.get("message"):
    print("GitHub API Error:", data["message"])
    exit()

deleted = 0

for branch in data:

    name = branch.get("name")

    if name and name.startswith("ai-fix-"):

        delete_url = f"https://api.github.com/repos/{REPO}/git/refs/heads/{name}"

        res = requests.delete(delete_url, headers=headers)

        if res.status_code == 204:
            print("Deleted:", name)
            deleted += 1
        else:
            print("Failed:", name, res.text)

print("\nTotal deleted:", deleted)
