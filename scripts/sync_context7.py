"""Request a Context7 refresh or submit the public GitHub repository if missing."""
import json
import os
import re
from http.client import HTTPSConnection


def post(path, data, key):
    # Keep credentials on the API host even if the server redirects.
    conn = HTTPSConnection("context7.com", timeout=45)
    try:
        conn.request("POST", path, json.dumps(data), {
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
        })
        response = conn.getresponse()
        body = response.read()
        try:
            return response.status, json.loads(body)
        except ValueError:
            raise SystemExit(f"Unexpected response from {path} (HTTP {response.status})")
    finally:
        conn.close()


def sync(repo, key):
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", repo):
        raise SystemExit("Set GITHUB_REPOSITORY to owner/name")
    if not key:
        raise SystemExit("Set CONTEXT7_API_KEY to a Context7 API key with write access")

    library = "/" + repo
    status, result = post("/api/v1/refresh", {"libraryName": library}, key)
    action = "Refresh"
    if status == 404 and result.get("error") == "library_not_found":
        action = "Submission"
        status, result = post("/api/v2/add/repo/github", {
            "docsRepoUrl": "https://github.com" + library,
        }, key)
        if status == 200 and result.get("libraryName") != library:
            raise SystemExit("Unexpected library ID. Check Context7 before retrying.")
    if status != 200 or result.get("error") or not result.get("message"):
        raise SystemExit(f"{action} failed (HTTP {status}, {result.get('error', 'unknown')})")
    print(f"{action} accepted. Check indexing at https://context7.com{library}")


if __name__ == "__main__":
    sync(os.environ.get("GITHUB_REPOSITORY", ""), os.environ.get("CONTEXT7_API_KEY"))
