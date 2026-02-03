# Application Guide – Simple Code Review Assistant

This doc has everything about the app: what it does, how to run it and example outputs.

---

## Application features

This is a **MCP server** called "Simple Code Review Assistant". It expose 3 tools that you can call from a client (or from an AI that talks MCP).

1. **get_repository**  
   Gets repo info from GitHub: name, description, default branch and URL. You can pass owner and repo or it use the ones from `.env` (GITHUB_REPO_OWNER, GITHUB_REPO_NAME).

2. **search_docs**  
   Search the markdown files in the `docs/` folder by keyword. It do a simple match (full phrase or any word) and return the matching file content.

3. **get_file_content**  
   Get a file (or directory listing) from a GitHub repo. You have to pass the path (e.g. README.md). Owner/repo can come from `.env` if you dont pass them.

GitHub tools need a token in `.env` (GITHUB_TOKEN). There is a simple in-memory rate limit so we dont hammer the API – max 30 github calls per minute.

---

## Prerequisites

- Python 3.11 or higher
- Create a virtual env and install deps: `pip install -r requirements.txt`
- For the GitHub tools you need a `.env` file with:
  - GITHUB_TOKEN
  - GITHUB_REPO_OWNER
  - GITHUB_REPO_NAME  

  Copy `.env.example` to `.env` and fill in your values.

---

## How to run

1. Go to the project folder (where server.py and client.py are).
2. Create and activate venv (if you havent):
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```
   On Windows use `venv\Scripts\activate`; on Mac/Linux use `source venv/bin/activate`.
3. Install: `pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and add your GitHub token and repo owner/name (needed for get_repository and get_file_content).
5. **Run the server** (optional if you only use the client):  
   `python server.py`  
   It wait on stdin. Normally you dont run this by hand – the client start it automatically.
6. **Run the client** (this is how you test the tools):  
   - All 3 tools: `python client.py --test-all`
   - Only GitHub tools: `python client.py --test-github`
   - Only docs search: `python client.py --test-docs`  

   The client spawn the server itself over stdio so you dont need two terminals.

---

## Examples and outputs

### Example 1: Search docs only

Command:

```bash
python client.py --test-docs
```

This call the search_docs tool with query "Configuration". Sample output:

```
--- Tool: search_docs ---
Arguments: {'query': 'Configuration'}
--- setup_guide.md ---
# Setup Guide

## Prerequisites

- Python 3.11 or higher
- GitHub account and personal access token
- Git installed on your system

## Installation Steps
...
## Configuration

Create a `.env` file with:
- GITHUB_TOKEN
- GITHUB_REPO_OWNER  
- GITHUB_REPO_NAME
...
```

So you get the content of any doc file that match the keyword.

---

### Example 2: GitHub tools when .env is missing

If you run the github tests without setting up .env (or with empty owner/repo), you get clear errors:

```bash
python client.py --test-github
```

Output look like:

```
--- Tool: get_repository ---
Arguments: {}
Error: owner and repo are required. Set GITHUB_REPO_OWNER and GITHUB_REPO_NAME in .env or pass owner/repo.

--- Tool: get_file_content ---
Arguments: {'path': 'README.md'}
Error: owner and repo are required. Set GITHUB_REPO_OWNER and GITHUB_REPO_NAME in .env or pass owner/repo.
```

Thats expected – just add your token and repo to .env.

---

### Example 3: GitHub tools when .env is set

Once .env has GITHUB_TOKEN, GITHUB_REPO_OWNER and GITHUB_REPO_NAME set to a real repo:

```bash
python client.py --test-github
```

You get something like:

```
--- Tool: get_repository ---
Arguments: {}
Repository: owner/repo-name
Description: Short description of the repo
Default branch: main
URL: https://github.com/owner/repo-name

--- Tool: get_file_content ---
Arguments: {'path': 'README.md'}
(content of README.md from the repo)
```

So get_repository give you the repo metadata and get_file_content give you the file body (or a directory listing if the path is a folder).

---

### Example 4: Run everything

```bash
python client.py --test-all
```

This run all three tools in one go: get_repository, get_file_content (README.md), and search_docs ("Configuration"). The output is the same as above but all three block one after the other. Good for a quick demo.

---

Thats it. For more on the assignment and project structure see README.md.
