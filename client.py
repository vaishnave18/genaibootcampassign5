import requests

BASE_URL = "http://127.0.0.1:8000"

def test_get_repository():
    print("Testing /get_repository ...")
    resp = requests.get(f"{BASE_URL}/get_repository")
    print("Status:", resp.status_code)
    print("Response:", resp.json())
    print("-" * 40)

def test_get_file_content():
    print("Testing /get_file_content ...")
    # Change 'README.md' to a file that exists in your GitHub repo if needed
    params = {"path": "README.md"}
    resp = requests.get(f"{BASE_URL}/get_file_content", params=params)
    print("Status:", resp.status_code)
    print("Response:", resp.json())
    print("-" * 40)

def test_search_docs():
    print("Testing /search_docs ...")
    params = {"query": "Configuration"}
    resp = requests.get(f"{BASE_URL}/search_docs", params=params)
    print("Status:", resp.status_code)
    print("Response:", resp.json())
    print("-" * 40)

if __name__ == "__main__":
    test_get_repository()
    test_get_file_content()
    test_search_docs()