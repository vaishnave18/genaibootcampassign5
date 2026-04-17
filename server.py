import os
import json
from pathlib import Path
from dotenv import load_dotenv
from fastapi import FastAPI
import requests
import time
import base64

load_dotenv()
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
GITHUB_REPO_OWNER = os.getenv("GITHUB_REPO_OWNER")
GITHUB_REPO_NAME = os.getenv("GITHUB_REPO_NAME")
DOCS_DIR = Path(__file__).parent / "docs"

_github_request_times = []

def _github_headers():
    return {
        "Accept": "application/vnd.github.v3+json",
        "Authorization": f"Bearer {GITHUB_TOKEN}"
    }

def _check_github_rate_limit():
    now = time.monotonic()
    while _github_request_times and now - _github_request_times[0] > 60:
        _github_request_times.pop(0)
    if len(_github_request_times) >= 30:
        return "Error: GitHub rate limit exceeded (30 requests/min). Please wait."
    _github_request_times.append(now)
    return None

app = FastAPI()

@app.get("/get_repository")
def get_repository():
    if not GITHUB_TOKEN or not GITHUB_REPO_OWNER or not GITHUB_REPO_NAME:
        return {"error": "GITHUB_TOKEN, GITHUB_REPO_OWNER, or GITHUB_REPO_NAME not set in .env"}
    rate_err = _check_github_rate_limit()
    if rate_err:
        return {"error": rate_err}
    url = f"https://api.github.com/repos/{GITHUB_REPO_OWNER}/{GITHUB_REPO_NAME}"
    resp = requests.get(url, headers=_github_headers())
    if resp.status_code != 200:
        return {"error": f"GitHub API returned {resp.status_code}: {resp.text}"}
    return resp.json()

@app.get("/get_file_content")
def get_file_content(path: str):
    if not path or not path.strip():
        return {"error": "File path is required."}
    if not GITHUB_TOKEN or not GITHUB_REPO_OWNER or not GITHUB_REPO_NAME:
        return {"error": "GITHUB_TOKEN, GITHUB_REPO_OWNER, or GITHUB_REPO_NAME not set in .env"}
    rate_err = _check_github_rate_limit()
    if rate_err:
        return {"error": rate_err}
    url = f"https://api.github.com/repos/{GITHUB_REPO_OWNER}/{GITHUB_REPO_NAME}/contents/{path}"
    resp = requests.get(url, headers=_github_headers())
    if resp.status_code != 200:
        return {"error": f"GitHub API returned {resp.status_code}: {resp.text}"}
    data = resp.json()
    if "content" in data:
        content = base64.b64decode(data["content"]).decode("utf-8")
        return {"content": content}
    return {"error": f"Unexpected response: {data}"}

@app.get("/search_docs")
def search_docs(query: str):
    if not query or not query.strip():
        return {"error": "Query is required for docs search."}
    if not DOCS_DIR.exists():
        return {"error": "Docs directory not found."}
    results = []
    for md_file in DOCS_DIR.glob("*.md"):
        with open(md_file, encoding="utf-8") as f:
            content = f.read()
            if query.lower() in content.lower():
                results.append(f"--- {md_file.name} ---\n" + content)
    if not results:
        return {"result": "No matches found."}
    return {"result": "\n\n".join(results)}

if __name__ == "__main__":
    import uvicorn
    print("Server running on http://127.0.0.1:8000")
    uvicorn.run("server:app", host="127.0.0.1", port=8000, reload=True)