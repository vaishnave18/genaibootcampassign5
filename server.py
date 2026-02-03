"""
MCP server. Does repo info, file content from github and search local docs.
"""

import base64
import os
import time
from pathlib import Path

import requests
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

load_dotenv()

# from .env
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "").strip()
GITHUB_REPO_OWNER = os.getenv("GITHUB_REPO_OWNER", "").strip()
GITHUB_REPO_NAME = os.getenv("GITHUB_REPO_NAME", "").strip()
DOCS_DIR = Path(__file__).resolve().parent / "docs"

# rate limit – max 30 github calls per minute
GITHUB_RATE_LIMIT_MAX = 30
GITHUB_RATE_LIMIT_WINDOW_SEC = 60
_github_request_times: list[float] = []


def _check_github_rate_limit() -> str | None:
    """rate limited? return msg else None"""
    now = time.monotonic()
    _github_request_times.append(now)
    # drop old ones
    while _github_request_times and _github_request_times[0] < now - GITHUB_RATE_LIMIT_WINDOW_SEC:
        _github_request_times.pop(0)
    if len(_github_request_times) > GITHUB_RATE_LIMIT_MAX:
        return "GitHub API rate limit exceeded. Please try again later."
    return None


def _github_headers() -> dict[str, str]:
    return {
        "Accept": "application/vnd.github.v3+json",
        "Authorization": f"Bearer {GITHUB_TOKEN}",
    }


mcp = FastMCP(
    name="Simple Code Review Assistant",
    instructions="Tools for repository info, file content from GitHub, and local docs search.",
)


@mcp.tool(description="get repo info from github (owner/repo or from env)")
def get_repository(owner: str | None = None, repo: str | None = None) -> str:
    """gets repo metadata from github"""
    try:
        o = (owner or GITHUB_REPO_OWNER).strip()
        r = (repo or GITHUB_REPO_NAME).strip()
        if not o or not r:
            return "Error: owner and repo are required. Set GITHUB_REPO_OWNER and GITHUB_REPO_NAME in .env or pass owner/repo."
        if not GITHUB_TOKEN:
            return "Error: GITHUB_TOKEN is not set in .env."
        err = _check_github_rate_limit()
        if err:
            return err
        url = f"https://api.github.com/repos/{o}/{r}"
        resp = requests.get(url, headers=_github_headers(), timeout=10)
        if resp.status_code != 200:
            return f"Error: GitHub API returned {resp.status_code}. {resp.text[:500]}"
        data = resp.json()
        name = data.get("full_name", data.get("name", "?"))
        desc = data.get("description") or "(no description)"
        default_branch = data.get("default_branch", "?")
        html_url = data.get("html_url", "?")
        return f"Repository: {name}\nDescription: {desc}\nDefault branch: {default_branch}\nURL: {html_url}"
    except requests.RequestException as e:
        return f"Error calling GitHub API: {e}"
    except Exception as e:
        return f"Error: {e}"


@mcp.tool(description="search docs folder by keyword")
def search_docs(query: str) -> str:
    """search md files for query"""
    try:
        if not query or not query.strip():
            return "Error: query is required."
        q = query.strip().lower()
        if not DOCS_DIR.is_dir():
            return f"Docs directory not found: {DOCS_DIR}"
        results: list[str] = []
        for path in sorted(DOCS_DIR.glob("*.md")):
            try:
                content = path.read_text(encoding="utf-8", errors="replace")
                if q in content.lower():
                    results.append(f"--- {path.name} ---\n{content[:2000]}")
                else:
                    # or match by words
                    words = q.split()
                    if any(w in content.lower() for w in words if len(w) > 1):
                        results.append(f"--- {path.name} ---\n{content[:2000]}")
            except Exception as e:
                results.append(f"--- {path.name} --- (read error: {e})")
        if not results:
            return f"No matches for '{query}' in docs."
        return "\n\n".join(results)
    except Exception as e:
        return f"Error: {e}"


@mcp.tool(description="get file from repo (path required, owner/repo from env)")
def get_file_content(path: str, owner: str | None = None, repo: str | None = None) -> str:
    """gets file content from github"""
    try:
        if not path or not path.strip():
            return "Error: path is required (e.g. README.md)."
        o = (owner or GITHUB_REPO_OWNER).strip()
        r = (repo or GITHUB_REPO_NAME).strip()
        if not o or not r:
            return "Error: owner and repo are required. Set GITHUB_REPO_OWNER and GITHUB_REPO_NAME in .env or pass owner/repo."
        if not GITHUB_TOKEN:
            return "Error: GITHUB_TOKEN is not set in .env."
        err = _check_github_rate_limit()
        if err:
            return err
        url = f"https://api.github.com/repos/{o}/{r}/contents/{path.strip()}"
        resp = requests.get(url, headers=_github_headers(), timeout=10)
        if resp.status_code == 404:
            return f"Not found: {path}"
        if resp.status_code != 200:
            return f"Error: GitHub API returned {resp.status_code}. {resp.text[:500]}"
        data = resp.json()
        if isinstance(data, list):
            names = [item.get("name", "?") for item in data]
            return f"Directory listing for {path}:\n" + "\n".join(names)
        raw = data.get("content")
        if not raw:
            return "No content in response."
        try:
            return base64.b64decode(raw).decode("utf-8")
        except UnicodeDecodeError:
            return "(Binary file; content not shown as text)"
    except requests.RequestException as e:
        return f"Error calling GitHub API: {e}"
    except Exception as e:
        return f"Error: {e}"


if __name__ == "__main__":
    mcp.run()
